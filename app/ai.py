import asyncio
import logging

from google import genai

from app.config import settings
from app.textbooks import find_relevant_text

logger = logging.getLogger(__name__)
_client = genai.Client(api_key=settings.gemini_api_key) if settings.gemini_api_key else None


async def tutor_answer(question: str, language: str = "Sorani Kurdish") -> str:
    question = question.strip()
    if not question:
        return "تکایە پرسیارەکەت بنووسە."
    if _client is None:
        return "AI هێشتا ئامادە نییە. تکایە API key لە ڕێگەی خاوەنی بۆتەکەوە دابنرێت."

    # PDF extraction is synchronous; keep it off the web/bot event loop.
    context = await asyncio.to_thread(find_relevant_text, question)
    prompt = (
        "You are Study with Future, a careful school tutor. "
        "Explain clearly at the student's level. Never invent textbook page citations. "
        f"Answer in {language}. If textbook context is provided, prioritize it and cite its filename/page. "
        "If the context does not contain the answer, say so and give a clearly labeled general explanation.\n\n"
        f"TEXTBOOK EXTRACTS:\n{context or 'No matching textbook extracts found.'}\n\n"
        f"STUDENT QUESTION:\n{question}"
    )
    try:
        response = await _client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
        )
        return response.text or "ببورە، وەڵامێک بەردەست نەبوو. دووبارە هەوڵ بدەرەوە."
    except Exception:
        logger.exception("Gemini tutor request failed")
        return "ببورە، لە پەیوەندی بە خزمەتگوزاری AI کێشەیەک ڕوویدا. تکایە دواتر هەوڵ بدەرەوە."
