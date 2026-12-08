import asyncio
import hashlib
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery, FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup,
    KeyboardButton, Message, ReplyKeyboardMarkup,
)
from app.config import settings
from app.database import (
    init_db, register_student, log_activity, get_language, set_language,
    get_progress, mark_lesson,
)
from app import ai, textbooks
from app.ai import tutor_answer

logging.basicConfig(level=logging.INFO)
dp = Dispatcher()
logger = logging.getLogger("study-with-future.bot")
_pending_quiz: set[int] = set()  # users whose next message is a quiz topic
LANG_NAMES = {"ckb": "کوردی سۆرانی", "ar": "العربية", "en": "English"}

def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📘 پرسیاری وانە"), KeyboardButton(text="📝 دروستکردنی پرسیار")],
            [KeyboardButton(text="📚 کتێبەکان"), KeyboardButton(text="📊 پێشکەوتن")],
            [KeyboardButton(text="🌐 زمان"), KeyboardButton(text="ℹ️ یارمەتی")],
        ],
        resize_keyboard=True,
    )

@dp.message(CommandStart())
async def start(message: Message):
    name = message.from_user.full_name if message.from_user else "Student"
    await register_student(message.from_user.id, name)
    await log_activity(message.from_user.id, "start")
    await message.answer(
        "سڵاو! بەخێربێیت بۆ 📚 Study with Future\n\n"
        "یاریدەدەری خوێندنەوەی قوتابیانە. پرسیارەکەت بنووسە؛ "
        "هەوڵ دەدەین بە پشتبەستن بە کتێبە بارکراوەکان وەڵامت بدەینەوە.\n\n"
        "بۆ دەستپێکردن دوگمەی «📘 پرسیاری وانە» یان /ask بەکاربهێنە.",
        reply_markup=main_keyboard(),
    )

@dp.message(Command("help"))
@dp.message(F.text == "ℹ️ یارمەتی")
async def help_message(message: Message):
    await message.answer(
        "📘 پرسیاری وانە: پرسیارەکەت بنووسە.\n"
        "📝 دروستکردنی پرسیار: جۆری وانە و بابەتەکە بنووسە.\n"
        "📚 کتێبەکان: زانیاریی بارکردنی کتێبەکان.\n"
        "هەروەها دەتوانیت /ask بەکاربهێنیت."
    )

@dp.message(Command("ask"))
async def ask_command(message: Message):
    question = (message.text or "").partition(" ")[2].strip()
    if not question:
        await message.answer("تکایە پرسیارەکەت لە دوای /ask بنووسە.")
        return
    await answer_question(message, question)

@dp.message(F.text == "📘 پرسیاری وانە")
async def ask_button(message: Message):
    await message.answer("پرسیارەکەت بنووسە. بۆ نموونە: یاسای جووڵەی نیوتن ڕوون بکەرەوە.")

def _book_id(path: str) -> str:
    return hashlib.sha1(path.encode()).hexdigest()[:12]

@dp.message(Command("books"))
@dp.message(F.text == "📚 کتێبەکان")
async def books_button(message: Message):
    books = await asyncio.to_thread(textbooks.list_books)
    if not books:
        await message.answer(
            "📚 هێشتا هیچ کتێبێک بارنەکراوە. کتێبی PDF لە فۆڵدەری textbooks/<پۆل>/<وانە>/ دابنێ "
            "(بۆ نموونە textbooks/grade-12/physics/) یان لە ڕێگەی ماڵپەڕەوە باریان بکە."
        )
        return
    shown = books[:30]
    rows = [[InlineKeyboardButton(text=f"{b['grade']} · {b['subject']} · {b['title']}"[:60],
                                  callback_data=f"book:{_book_id(b['path'])}")] for b in shown]
    extra = f"\n(تەنها {len(shown)} لە {len(books)} نیشان دراوە)" if len(books) > len(shown) else ""
    await message.answer("📚 کتێبەکان — کتێبێک هەڵبژێرە بۆ ناردنی PDF:" + extra,
                         reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))

@dp.callback_query(F.data.startswith("book:"))
async def send_book(call: CallbackQuery):
    wanted = (call.data or "")[5:]
    books = await asyncio.to_thread(textbooks.list_books)
    book = next((b for b in books if _book_id(b["path"]) == wanted), None)
    path = textbooks.safe_path(book["path"]) if book else None
    if not path:
        await call.answer("کتێبەکە نەدۆزرایەوە.", show_alert=True)
        return
    if path.stat().st_size > 49 * 1024 * 1024:
        await call.answer("فایلەکە لە ٥٠MB گەورەترە و تێلیگرام ناتوانێت بینێرێت.", show_alert=True)
        return
    await call.answer()
    try:
        await call.message.answer_document(FSInputFile(path, filename=path.name))
    except Exception:
        logger.exception("Sending book failed")
        await call.message.answer("نەتوانرا کتێبەکە بنێردرێت. دووبارە هەوڵ بدەرەوە.")

@dp.message(F.text == "📊 پێشکەوتن")
@dp.message(Command("progress"))
async def progress_button(message: Message):
    if not message.from_user:
        return
    data = await get_progress(f"tg:{message.from_user.id}")
    t = data["totals"]
    acc = f"{t['quiz_accuracy_percent']}%" if t["quiz_accuracy_percent"] is not None else "—"
    lines = [
        "📊 پێشکەوتنی تۆ",
        f"❓ پرسیارە کراوەکان: {t['questions_asked']}",
        f"✅ وانە تەواوکراوەکان: {t['lessons_completed']}",
        f"📝 تاقیکردنەوەکان: {t['quizzes_taken']} (دروستی: {acc})",
    ]
    if data["lessons"]:
        lines.append("\nوانە تەواوکراوەکان:")
        lines += [f"• {l['topic']}" for l in data["lessons"][:8]]
    lines.append("\nبۆ تۆمارکردنی وانەیەک: /done ناوی وانە")
    await message.answer("\n".join(lines))

@dp.message(Command("done"))
async def done_command(message: Message):
    topic = (message.text or "").partition(" ")[2].strip()
    if not topic or not message.from_user:
        await message.answer("بەم شێوەیە بنووسە: /done ناوی وانەکە")
        return
    created = await mark_lesson(f"tg:{message.from_user.id}", "", "", topic)
    await message.answer("✅ وانەکە تۆمار کرا." if created else "ئەم وانەیە پێشتر تۆمار کراوە.")

@dp.message(F.text == "🌐 زمان")
@dp.message(Command("language"))
async def language_button(message: Message):
    rows = [[InlineKeyboardButton(text=name, callback_data=f"lang:{code}")] for code, name in LANG_NAMES.items()]
    await message.answer("🌐 زمانی وەڵامەکان هەڵبژێرە:", reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))

@dp.callback_query(F.data.startswith("lang:"))
async def pick_language(call: CallbackQuery):
    code = (call.data or "")[5:]
    if code not in LANG_NAMES:
        await call.answer()
        return
    await set_language(call.from_user.id, code)
    await call.answer(f"✅ {LANG_NAMES[code]}")
    if call.message:
        await call.message.answer(f"✅ زمانی وەڵامەکان: {LANG_NAMES[code]}")

@dp.message(F.text == "📝 دروستکردنی پرسیار")
@dp.message(Command("quiz"))
async def question_button(message: Message):
    topic = (message.text or "").partition(" ")[2].strip() if (message.text or "").startswith("/quiz") else ""
    if topic:
        await send_quiz(message, topic)
        return
    if message.from_user:
        _pending_quiz.add(message.from_user.id)
    await message.answer("بابەت و پۆلەکەت بنووسە؛ بۆ نموونە: پۆلی ١٢، فیزیا، جووڵەی سووڕانەوە.")

async def send_quiz(message: Message, topic: str):
    lang = await get_language(message.from_user.id) if message.from_user else "ckb"
    status = await message.answer("⏳ پرسیارەکان دروست دەکرێن...")
    result = await ai.make_quiz(topic, lang, n=5)
    if not result["ok"]:
        await status.edit_text(result["message"])
        return
    await status.delete()
    for q in result["questions"]:
        try:
            await message.answer_poll(
                question=q["q"][:300], options=[o[:100] for o in q["options"]], type="quiz",
                correct_option_id=q["answer_index"], is_anonymous=False,
                explanation=(q["explanation"][:200] or None),
            )
        except Exception:
            logger.exception("Sending quiz poll failed")
    if message.from_user:
        await log_activity(message.from_user.id, "quiz", topic)

@dp.message(F.text)
async def text_message(message: Message):
    text = (message.text or "").strip()
    if len(text) < 2 or text.startswith("/"):
        return
    if message.from_user and message.from_user.id in _pending_quiz:
        _pending_quiz.discard(message.from_user.id)
        await send_quiz(message, text)
        return
    await answer_question(message, text)

async def _reply_long(status: Message, text: str):
    chunks = [text[i:i + 4000] for i in range(0, len(text), 4000)] or [text]
    try:
        await status.edit_text(chunks[0])
    except Exception:
        await status.answer(chunks[0])
    for extra in chunks[1:]:
        await status.answer(extra)

async def answer_question(message: Message, question: str):
    status = await message.answer("⏳ تکایە چاوەڕێ بکە، وانەکەت دەخوێنمەوە...")
    lang = await get_language(message.from_user.id) if message.from_user else "ckb"
    try:
        result = await ai.ask(question, lang)
    except Exception:
        logger.exception("Tutor failed")
        await status.edit_text("ببورە، کێشەیەک ڕوویدا. دووبارە هەوڵ بدەرەوە.")
        return
    answer = result["answer"]
    if result["sources"]:
        answer += "\n\n📚 " + "، ".join(f"{s['file']} (ل. {s['page']})" for s in result["sources"][:3])
    await _reply_long(status, answer)
    if message.from_user and result["ok"]:
        await log_activity(message.from_user.id, "ask", question)

@dp.errors()
async def on_error(event):
    logger.error("Unhandled bot error: %s", type(event.exception).__name__, exc_info=event.exception)
    return True

async def main():
    if not settings.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing. Configure it in the deployment environment.")
    await init_db()
    bot = Bot(token=settings.telegram_bot_token)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
