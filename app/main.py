"""Study with Future — Grade 12 Scientific Telegram bot."""
import asyncio
import logging
import re
from collections import defaultdict

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery, FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup,
    KeyboardButton, Message, ReplyKeyboardMarkup,
)
from app.config import settings
from app.database import (
    init_db, register_student, log_activity, get_language, set_language,
    get_progress, mark_lesson, add_event,
)
from app import ai, textbooks

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("study-with-future.bot")
dp = Dispatcher()

# Per-user wizard state. The key is the Telegram user ID, never the group chat ID.
STATE: dict[int, dict] = defaultdict(dict)
LANG_NAMES = {"ckb": "کوردی سۆرانی", "ar": "العربية", "en": "English"}
SUBJECTS = {
    "physics": "⚛️ فیزیا",
    "chemistry": "🧪 کیمیا",
    "biology": "🧬 زیندەزانی",
    "mathematics": "📐 بیرکاری",
    "english": "🇬🇧 ئینگلیزی",
    "arabic": "🇸🇦 عەرەبی",
    "kurdish": "📘 کوردی",
    "islamic-education": "🕌 پەروەردەی ئیسلامی",
}
SUBJECT_ALIASES = {
    "فیزیا": "physics", "فیزیک": "physics", "physics": "physics",
    "کیمیا": "chemistry", "chemistry": "chemistry",
    "زیندەزانی": "biology", "بایۆلۆجی": "biology", "biology": "biology",
    "بیرکاری": "mathematics", "ماث": "mathematics", "mathematics": "mathematics",
    "english": "english", "ئینگلیزی": "english",
    "عەرەبی": "arabic", "arabic": "arabic",
    "کوردی": "kurdish", "kurdish": "kurdish",
    "پەروەردەی ئیسلامی": "islamic-education",
}


def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 کتێبەکان"), KeyboardButton(text="📖 هەڵبژاردنی بابەت")],
            [KeyboardButton(text="🤖 مامۆستای AI")],
            [KeyboardButton(text="📊 دروستکردنی Poll"), KeyboardButton(text="📝 تاقیکردنەوە")],
            [KeyboardButton(text="📈 پێشکەوتنم"), KeyboardButton(text="🌐 زمان")],
            [KeyboardButton(text="ℹ️ یارمەتی")],
        ],
        resize_keyboard=True,
        input_field_placeholder="پرسیارەکەت بنووسە یان مێنیو هەڵبژێرە...",
    )


def subject_keyboard(prefix: str = "subject"):
    rows, row = [], []
    for slug, label in SUBJECTS.items():
        row.append(InlineKeyboardButton(text=label, callback_data=f"{prefix}:{slug}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _is_group(message: Message) -> bool:
    return bool(message.chat and message.chat.type in ("group", "supergroup"))


def _owner(user_id: int) -> bool:
    return bool(settings.bot_owner_id and user_id == settings.bot_owner_id)


async def _ensure_student(message: Message):
    if message.from_user:
        await register_student(message.from_user.id, message.from_user.full_name or "Student")


async def _start_menu(message: Message):
    await _ensure_student(message)
    await message.answer(
        "سڵاو! بەخێربێیت بۆ 📚 Study with Future\n\n"
        "🎓 ئەم بۆتە تایبەتە بە پۆلی ١٢ی زانستی.\n"
        "بابەت هەڵبژێرە، پرسیار بکە، کتێب ببینە یان Poll دروست بکە.",
        reply_markup=main_keyboard(),
    )


@dp.message(CommandStart())
async def start(message: Message):
    await _start_menu(message)


@dp.message(Command("menu"))
@dp.message(F.text == "🤖 مامۆستای AI")
async def menu(message: Message):
    await _start_menu(message)


@dp.message(Command("help"))
@dp.message(F.text == "ℹ️ یارمەتی")
async def help_message(message: Message):
    await message.answer(
        "📚 /books — کتێبەکان\n"
        "🤖 /ask پرسیار — پرسیار لە مامۆستای AI\n"
        "📊 /poll — دروستکردنی Poll لە گرووپ یان چاتی تایبەتی\n"
        "📝 /quiz بابەت — تاقیکردنەوە\n"
        "📈 /progress — پێشکەوتنی تۆ\n"
        "🌐 /language — گۆڕینی زمان\n"
        "🏠 /menu — مێنیو\n\n"
        "لە گرووپدا وشەی Mirai بنووسە بۆ بانگکردنی مامۆستای AI. "
        "بۆت تەنها وەڵامی بانگکردن و فرمانەکان دەداتەوە."
    )


@dp.message(Command("admin"))
async def admin_panel(message: Message):
    if not message.from_user or not _owner(message.from_user.id):
        await message.answer("⛔ ئەم بەشە تەنها بۆ خاوەنی بۆتە.")
        return
    books = await asyncio.to_thread(textbooks.list_books)
    grade_books = [b for b in books if b["grade"] == "grade-12"]
    await message.answer(
        "🛠️ بەشی خاوەن\n"
        f"📚 کتێبی پۆلی ١٢: {len(grade_books)}\n"
        f"🤖 Gemini: {'ئامادە' if settings.gemini_api_key else 'کلیلی API دانەنراوە'}\n"
        "📌 کتێبەکان لە GitHub لە textbooks/grade-12/<subject>/ دابنێ."
    )


@dp.message(Command("ask"))
async def ask_command(message: Message):
    question = (message.text or "").partition(" ")[2].strip()
    if not question:
        await message.answer("بەم شێوەیە بنووسە: /ask یاسای نیوتن ڕوون بکەرەوە")
        return
    await answer_question(message, question)


@dp.message(F.text == "📘 پرسیاری وانە")
@dp.message(F.text == "🤖 مامۆستای AI")
async def ask_button(message: Message):
    await message.answer("پرسیارەکەت بنووسە. بۆ نموونە: یاسای جووڵەی نیوتن ڕوون بکەرەوە.")


async def answer_question(message: Message, question: str):
    if not message.from_user:
        return
    user_id = message.from_user.id
    state = STATE[user_id]
    subject = state.get("subject", "")
    status = await message.answer("⏳ تکایە چاوەڕێ بکە، وانەکەت دەخوێنمەوە...")
    try:
        lang = await get_language(user_id)
        result = await ai.ask(question, lang, grade="grade-12", subject=subject)
        answer = result["answer"]
        if result.get("sources"):
            answer += "\n\n📚 سەرچاوە: " + "، ".join(
                f'{s["file"]} (ل. {s["page"]})' for s in result["sources"][:3]
            )
        chunks = [answer[i:i + 3900] for i in range(0, len(answer), 3900)] or [answer]
        await status.edit_text(chunks[0])
        for chunk in chunks[1:]:
            await message.answer(chunk)
        if result.get("ok"):
            await add_event(f"tg:{user_id}", "ask", question[:300])
    except Exception:
        logger.exception("Tutor request failed")
        await status.edit_text("ببورە، کێشەیەک ڕوویدا. تکایە دووبارە هەوڵ بدەرەوە.")



@dp.message(Command("study"))
@dp.message(F.text == "📖 هەڵبژاردنی بابەت")
async def study_start(message: Message):
    if not message.from_user:
        return
    STATE[message.from_user.id] = {"flow": "study_subject"}
    await message.answer("📖 وانەی خوێندنت هەڵبژێرە:", reply_markup=subject_keyboard("studysub"))


@dp.callback_query(F.data.startswith("studysub:"))
async def study_subject(call: CallbackQuery):
    subject = (call.data or "").split(":", 1)[1]
    if subject not in SUBJECTS:
        await call.answer("بابەتەکە نادروستە.", show_alert=True)
        return
    STATE[call.from_user.id] = {"flow": "study_chapter", "subject": subject}
    await call.answer()
    if call.message:
        await call.message.answer(f"✅ بابەت: {SUBJECTS[subject]}\\nژمارە یان ناوی بەش بنووسە (بۆ نموونە: Chapter 1).")


@dp.message(Command("books"))
@dp.message(F.text == "📚 کتێبەکان")
async def books_button(message: Message):
    books = await asyncio.to_thread(textbooks.list_books)
    books = [b for b in books if b["grade"] == "grade-12"]
    if not books:
        await message.answer(
            "📚 هێشتا کتێبێک بارنەکراوە. PDF ـەکانت لە GitHub لەم فۆڵدەرانە دابنێ:\n"
            "textbooks/grade-12/physics/\ntextbooks/grade-12/chemistry/\n"
            "textbooks/grade-12/biology/\ntextbooks/grade-12/mathematics/\n"
            "پاشان Deploy نوێ بکەرەوە."
        )
        return
    rows = []
    for b in books[:40]:
        title = f'{SUBJECTS.get(b["subject"], b["subject"])} · {b["title"]}'
        rows.append([InlineKeyboardButton(text=title[:60], callback_data=f'book:{_book_id(b["path"])}')])
    await message.answer(f"📚 کتێبەکانی پۆلی ١٢ ({len(books)} فایل)\nکتێبێک هەڵبژێرە:", reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


def _book_id(path: str) -> str:
    import hashlib
    return hashlib.sha1(path.encode()).hexdigest()[:12]


@dp.callback_query(F.data.startswith("book:"))
async def send_book(call: CallbackQuery):
    wanted = (call.data or "")[5:]
    books = await asyncio.to_thread(textbooks.list_books)
    book = next((b for b in books if b["grade"] == "grade-12" and _book_id(b["path"]) == wanted), None)
    path = textbooks.safe_path(book["path"]) if book else None
    if not path:
        await call.answer("کتێبەکە نەدۆزرایەوە.", show_alert=True)
        return
    if path.stat().st_size > 49 * 1024 * 1024:
        await call.answer("فایلەکە لە سنووری ناردنی Telegram گەورەترە.", show_alert=True)
        return
    await call.answer()
    await call.message.answer_document(FSInputFile(path, filename=path.name))


@dp.message(Command("poll"))
@dp.message(F.text == "📊 دروستکردنی Poll")
async def poll_start(message: Message):
    if not message.from_user:
        return
    STATE[message.from_user.id] = {"flow": "poll_subject"}
    await message.answer("📊 بۆ دروستکردنی Poll، وانە هەڵبژێرە:", reply_markup=subject_keyboard("pollsub"))


@dp.callback_query(F.data.startswith("pollsub:"))
async def poll_subject(call: CallbackQuery):
    if not call.from_user:
        return
    subject = (call.data or "").split(":", 1)[1]
    if subject not in SUBJECTS:
        await call.answer("بابەتەکە نادروستە.", show_alert=True)
        return
    STATE[call.from_user.id] = {"flow": "poll_chapter", "subject": subject}
    await call.answer()
    await call.message.answer(
        f"✅ بابەت: {SUBJECTS[subject]}\nئێستا ژمارەی بەش یان ناوی Chapter بنووسە (بۆ نموونە: Chapter 1)."
    )


@dp.message(Command("quiz"))
@dp.message(F.text == "📝 تاقیکردنەوە")
async def quiz_start(message: Message):
    if not message.from_user:
        return
    topic = (message.text or "").partition(" ")[2].strip() if (message.text or "").startswith("/quiz") else ""
    if topic:
        await send_quiz(message, topic, STATE[message.from_user.id].get("subject", ""))
        return
    STATE[message.from_user.id] = {"flow": "quiz_subject"}
    await message.answer("📝 بۆ تاقیکردنەوە، وانە هەڵبژێرە:", reply_markup=subject_keyboard("quizsub"))


@dp.callback_query(F.data.startswith("quizsub:"))
async def quiz_subject(call: CallbackQuery):
    if not call.from_user:
        return
    subject = (call.data or "").split(":", 1)[1]
    if subject not in SUBJECTS:
        await call.answer("بابەتەکە نادروستە.", show_alert=True)
        return
    STATE[call.from_user.id] = {"flow": "quiz_topic", "subject": subject}
    await call.answer()
    await call.message.answer(f"بابەت: {SUBJECTS[subject]}\nناوی بەش یان وانە بنووسە بۆ تاقیکردنەوە.")


async def send_quiz(message: Message, topic: str, subject: str = ""):
    if not message.from_user:
        return
    lang = await get_language(message.from_user.id)
    status = await message.answer("⏳ پرسیارەکان دروست دەکرێن...")
    result = await ai.make_quiz(topic, lang, grade="grade-12", subject=subject, n=5)
    if not result["ok"]:
        await status.edit_text(result["message"])
        return
    await status.delete()
    for q in result["questions"]:
        await message.answer_poll(
            question=q["q"][:300],
            options=[o[:100] for o in q["options"]],
            type="quiz",
            correct_option_id=q["answer_index"],
            is_anonymous=False,
            explanation=(q["explanation"][:200] or None),
        )
    await add_event(f"tg:{message.from_user.id}", "quiz", topic[:300])


@dp.message(Command("language"))
@dp.message(F.text == "🌐 زمان")
async def language_button(message: Message):
    rows = [[InlineKeyboardButton(text=name, callback_data=f"lang:{code}")] for code, name in LANG_NAMES.items()]
    await message.answer("🌐 زمانی وەڵامەکان هەڵبژێرە:", reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


@dp.callback_query(F.data.startswith("lang:"))
async def pick_language(call: CallbackQuery):
    code = (call.data or "").split(":", 1)[1]
    if code not in LANG_NAMES:
        await call.answer()
        return
    await set_language(call.from_user.id, code)
    await call.answer(f"✅ {LANG_NAMES[code]}")
    if call.message:
        await call.message.answer(f"✅ زمانی وەڵامەکان: {LANG_NAMES[code]}")


@dp.message(Command("progress"))
@dp.message(F.text == "📈 پێشکەوتنم")
async def progress_button(message: Message):
    if not message.from_user:
        return
    data = await get_progress(f"tg:{message.from_user.id}")
    totals = data["totals"]
    accuracy = f'{totals["quiz_accuracy_percent"]}%' if totals["quiz_accuracy_percent"] is not None else "—"
    await message.answer(
        "📈 پێشکەوتنی تۆ\n"
        f'❓ پرسیارەکان: {totals["questions_asked"]}\n'
        f'📝 تاقیکردنەوەکان: {totals["quizzes_taken"]}\n'
        f'🎯 ڕێژەی وەڵامی ڕاست: {accuracy}\n'
        f'✅ وانە تەواوکراوەکان: {totals["lessons_completed"]}'
    )


@dp.message(Command("done"))
async def done_command(message: Message):
    if not message.from_user:
        return
    topic = (message.text or "").partition(" ")[2].strip()
    if not topic:
        await message.answer("بەم شێوەیە بنووسە: /done ناوی وانە")
        return
    created = await mark_lesson(f"tg:{message.from_user.id}", "grade-12", STATE[message.from_user.id].get("subject", ""), topic)
    await message.answer("✅ وانەکە تۆمار کرا." if created else "ئەم وانەیە پێشتر تۆمار کراوە.")


@dp.message(F.text)
async def text_router(message: Message):
    if not message.from_user:
        return
    text = (message.text or "").strip()
    if len(text) < 2 or text.startswith("/"):
        return
    user_id = message.from_user.id
    state = STATE[user_id]
    flow = state.get("flow")

    # Group messages are ignored unless the bot is explicitly called by its name.
    if _is_group(message):
        called = bool(re.match(r"^(mirai|مێرای|میرای)\b", text, flags=re.IGNORECASE))
        if not called:
            return
        text = re.sub(r"^(mirai|مێرای|میرای)\b[,:؛،.!؟\s-]*", "", text, flags=re.IGNORECASE).strip()
        if not text:
            await message.answer("سڵاو! بۆ مێنیو /menu بنێرە، یان پرسیارەکەت لە دوای Mirai بنووسە.")
            return

    if flow == "poll_chapter":
        state["chapter"] = text[:100]
        state["flow"] = "poll_lesson"
        await message.answer("ناوی وانە/کارت بنووسە، یان «هەموو بەشەکە» بنووسە.")
        return
    if flow == "poll_lesson":
        state["lesson"] = text[:120]
        state["flow"] = "poll_count"
        await message.answer("چەند پرسیار دروست بکرێت؟ ژمارەیەک لە 1 تا 10 بنووسە.")
        return
    if flow == "poll_count":
        if not text.isdigit() or not 1 <= int(text) <= 10:
            await message.answer("تکایە ژمارەیەک لە 1 تا 10 بنووسە.")
            return
        state["count"] = int(text)
        state["flow"] = "poll_difficulty"
        await message.answer("ئاستی پرسیارەکان هەڵبژێرە: ئاسان، مامناوەند، یان قورس.")
        return
    if flow == "poll_difficulty":
        state["difficulty"] = text[:30]
        topic = f'{state.get("chapter", "")} — {state.get("lesson", "")} — ئاست: {text}'
        subject = state.get("subject", "")
        lang = await get_language(user_id)
        status = await message.answer("⏳ Poll ـەکان دروست دەکرێن...")
        result = await ai.make_quiz(topic, lang, grade="grade-12", subject=subject, n=state.get("count", 5))
        if not result["ok"]:
            await status.edit_text(result["message"])
        else:
            await status.edit_text(f'✅ {len(result["questions"])} پرسیار ئامادەیە. لە {message.chat.type} دەنێردرێت:')
            for q in result["questions"]:
                await message.answer_poll(
                    question=q["q"][:300], options=[o[:100] for o in q["options"]],
                    type="quiz", correct_option_id=q["answer_index"],
                    is_anonymous=False, explanation=(q["explanation"][:200] or None),
                )
            await add_event(f"tg:{user_id}", "poll", topic[:300])
        STATE[user_id] = {"subject": subject}
        return
    if flow == "quiz_topic":
        subject = state.get("subject", "")
        STATE[user_id] = {"subject": subject}
        await send_quiz(message, text, subject)
        return

    # Private chat defaults to tutor; group only replies to explicit Mirai invocation.
    if text:
        await answer_question(message, text)


@dp.errors()
async def on_error(event):
    logger.error("Unhandled bot error: %s", type(event.exception).__name__, exc_info=event.exception)
    return True


async def main():
    if not settings.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing. Set it in Railway Variables.")
    await init_db()
    bot = Bot(token=settings.telegram_bot_token)
    logger.info("Starting Study with Future Telegram bot")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
