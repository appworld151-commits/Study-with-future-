"""Gemini tutor: answers, quizzes, caching and clear error reporting."""
import asyncio
import json
import logging
import re
import time
from collections import OrderedDict

from app.config import settings
from app.textbooks import find_relevant

logger = logging.getLogger("study-with-future.ai")

try:  # the package is a hard requirement, but never let an import problem kill the web server
    from google import genai
    from google.genai import types as genai_types
except Exception as exc:  # pragma: no cover
    genai = None
    genai_types = None
    logger.error("google-genai import failed: %s", exc)

_client = genai.Client(api_key=settings.gemini_api_key) if (genai and settings.gemini_api_key) else None

LANGS = {
    "ckb": "Sorani Kurdish (Central Kurdish, Arabic script)",
    "ar": "Modern Standard Arabic",
    "en": "English",
}
LANG_ALIASES = {"sorani kurdish": "ckb", "kurdish": "ckb", "arabic": "ar", "english": "en"}

MESSAGES = {
    "no_key": {
        "ckb": "AI هێشتا ئامادە نییە: GEMINI_API_KEY لە ڕێکخستنەکانی سێرڤەر دانەنراوە.",
        "ar": "المعلم الذكي غير جاهز: لم يتم ضبط GEMINI_API_KEY على الخادم.",
        "en": "The AI tutor is not configured: GEMINI_API_KEY is not set on the server.",
    },
    "rate_limited": {
        "ckb": "خزمەتگوزاری AI ئێستا زۆر داواکاری هەیە. کەمێک چاوەڕێ بکە و دووبارە هەوڵ بدەرەوە.",
        "ar": "خدمة الذكاء الاصطناعي مشغولة حاليا. انتظر قليلا ثم حاول مرة أخرى.",
        "en": "The AI service is busy or over its quota. Please wait a moment and try again.",
    },
    "timeout": {
        "ckb": "وەڵامەکە زۆر خایاند. دووبارە هەوڵ بدەرەوە.",
        "ar": "استغرق الرد وقتا طويلا. حاول مرة أخرى.",
        "en": "The AI took too long to respond. Please try again.",
    },
    "auth": {
        "ckb": "کلیلی Gemini دروست نییە یان ڕێگەپێدراو نییە. خاوەنی سێرڤەر دەبێت بیگۆڕێت.",
        "ar": "مفتاح Gemini غير صالح أو غير مصرح به. على مالك الخادم تغييره.",
        "en": "The Gemini API key is invalid or not authorized. The server owner must fix it.",
    },
    "empty": {
        "ckb": "ببورە، وەڵامێک بەردەست نەبوو. دووبارە هەوڵ بدەرەوە.",
        "ar": "عذرا، لم يتوفر رد. حاول مرة أخرى.",
        "en": "Sorry, no answer was produced. Please try again.",
    },
    "error": {
        "ckb": "لە پەیوەندی بە خزمەتگوزاری AI کێشەیەک ڕوویدا. تکایە دواتر هەوڵ بدەرەوە.",
        "ar": "حدثت مشكلة في الاتصال بخدمة الذكاء الاصطناعي. حاول لاحقا.",
        "en": "There was a problem contacting the AI service. Please try again later.",
    },
}


def norm_lang(lang: str | None) -> str:
    lang = (lang or "").strip().lower()
    if lang in LANGS or lang == "auto":
        return lang
    return LANG_ALIASES.get(lang, "ckb")


def msg(code: str, lang: str) -> str:
    return MESSAGES[code].get(lang if lang in LANGS else "ckb") or MESSAGES[code]["en"]


class AIError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def _classify(exc: Exception) -> str:
    text = f"{type(exc).__name__} {exc}".lower()
    if isinstance(exc, asyncio.TimeoutError) or "timeout" in text or "deadline" in text:
        return "timeout"
    if "429" in text or "quota" in text or "resource_exhausted" in text or "rate" in text:
        return "rate_limited"
    if "401" in text or "403" in text or "api key" in text or "permission" in text or "unauthenticated" in text:
        return "auth"
    return "error"


# ---- small TTL/LRU cache so identical questions do not hit the API twice ----
_CACHE: "OrderedDict[tuple, tuple[float, dict]]" = OrderedDict()
_CACHE_MAX = 300
_CACHE_TTL = 3600


def _cache_get(key):
    hit = _CACHE.get(key)
    if hit and time.time() - hit[0] < _CACHE_TTL:
        _CACHE.move_to_end(key)
        return hit[1]
    _CACHE.pop(key, None)
    return None


def _cache_put(key, value):
    _CACHE[key] = (time.time(), value)
    _CACHE.move_to_end(key)
    while len(_CACHE) > _CACHE_MAX:
        _CACHE.popitem(last=False)


async def _generate(prompt: str, json_mode: bool = False) -> str:
    if _client is None:
        raise AIError("no_key")
    config = genai_types.GenerateContentConfig(response_mime_type="application/json") if json_mode else None
    try:
        response = await asyncio.wait_for(
            _client.aio.models.generate_content(model=settings.gemini_model, contents=prompt, config=config),
            timeout=60,
        )
    except Exception as exc:
        code = _classify(exc)
        logger.error("Gemini call failed (%s): %s", code, type(exc).__name__)
        raise AIError(code) from exc
    text = (response.text or "").strip()
    if not text:
        raise AIError("empty")
    return text


def _lang_instruction(lang: str) -> str:
    if lang == "auto":
        return "Answer in the same language as the student's question (Sorani Kurdish, Arabic or English)."
    return f"Answer in {LANGS[lang]}."


async def ask(question: str, lang: str = "ckb", grade: str = "", subject: str = "") -> dict:
    """Returns {"ok": bool, "answer": str, "sources": [...], "error": code|None}."""
    lang = norm_lang(lang)
    ui_lang = lang if lang != "auto" else "ckb"
    question = (question or "").strip()[:2000]
    if _client is None:
        return {"ok": False, "answer": msg("no_key", ui_lang), "sources": [], "error": "no_key"}
    key = (re.sub(r"\s+", " ", question.lower()), lang, grade, subject)
    cached = _cache_get(key)
    if cached:
        return {**cached, "cached": True}

    hits = await asyncio.to_thread(find_relevant, question, 4, grade, subject)
    context = "\n\n---\n\n".join(f"[book: {h['file']} | page: {h['page']}]\n{h['text'][:3500]}" for h in hits)
    level = grade.replace("grade-", "Grade ") if grade and grade != "other" else "school level"
    prompt = (
        "You are Study with Future, a careful and encouraging school tutor.\n"
        f"The student is at {level}" + (f", subject: {subject}" if subject and subject != "general" else "") + ".\n"
        f"{_lang_instruction(lang)}\n"
        "Explain step by step with short numbered steps, define key terms, and finish with a one-line summary. "
        "Use plain text (no markdown tables). For maths and science show the working. "
        "If textbook extracts are provided, prioritize them and cite the book filename and page. "
        "Never invent citations. If the extracts do not answer the question, say so and give a clearly "
        "labeled general explanation.\n\n"
        f"TEXTBOOK EXTRACTS:\n{context or 'No matching textbook extracts found.'}\n\n"
        f"STUDENT QUESTION:\n{question}"
    )
    try:
        answer = await _generate(prompt)
    except AIError as err:
        return {"ok": False, "answer": msg(err.code, ui_lang), "sources": [], "error": err.code}
    result = {
        "ok": True,
        "answer": answer,
        "sources": [{"file": h["file"], "path": h["path"], "page": h["page"]} for h in hits],
        "error": None,
    }
    _cache_put(key, result)
    return result


async def tutor_answer(question: str, language: str = "Sorani Kurdish") -> str:
    """Backward compatible helper used by the Telegram bot."""
    result = await ask(question, language)
    return result["answer"]


async def make_quiz(topic: str, lang: str = "ckb", grade: str = "", subject: str = "", n: int = 5) -> dict:
    """Multiple-choice quiz as {"ok", "questions": [{q, options[4], answer_index, explanation}], "error"}."""
    lang = norm_lang(lang)
    if lang == "auto":
        lang = "ckb"
    if _client is None:
        return {"ok": False, "questions": [], "error": "no_key", "message": msg("no_key", lang)}
    n = max(1, min(int(n), 10))
    hits = await asyncio.to_thread(find_relevant, topic, 3, grade, subject)
    context = "\n\n".join(f"[{h['file']} p.{h['page']}]\n{h['text'][:2500]}" for h in hits)
    prompt = (
        f"Create {n} multiple-choice quiz questions for a student"
        + (f" in {grade.replace('grade-', 'Grade ')}" if grade and grade != "other" else "")
        + (f", subject {subject}" if subject and subject != "general" else "")
        + f" on the topic: {topic}.\nWrite everything in {LANGS[lang]}.\n"
        "Use the textbook extracts if relevant. Return ONLY JSON: a list of objects with keys "
        '"q" (string), "options" (exactly 4 strings), "answer_index" (0-3), "explanation" (short string).\n\n'
        f"TEXTBOOK EXTRACTS:\n{context or 'none'}"
    )
    try:
        raw = await _generate(prompt, json_mode=True)
    except AIError as err:
        return {"ok": False, "questions": [], "error": err.code, "message": msg(err.code, lang)}
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            data = data.get("questions", [])
        questions = []
        for item in data:
            opts = [str(o) for o in item["options"]]
            idx = int(item["answer_index"])
            if len(opts) == 4 and 0 <= idx < 4 and str(item["q"]).strip():
                questions.append({"q": str(item["q"]), "options": opts, "answer_index": idx,
                                  "explanation": str(item.get("explanation", ""))})
        if not questions:
            raise ValueError("no valid questions")
    except Exception:
        logger.error("Quiz JSON could not be parsed")
        return {"ok": False, "questions": [], "error": "empty", "message": msg("empty", lang)}
    return {"ok": True, "questions": questions[:n], "error": None}
