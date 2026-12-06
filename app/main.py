import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from app.config import settings
from app.database import init_db, register_student, log_activity
from app.ai import tutor_answer

logging.basicConfig(level=logging.INFO)
dp = Dispatcher()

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

@dp.message(F.text == "📚 کتێبەکان")
async def books_button(message: Message):
    await message.answer(
        "📚 کتێبەکان لە فۆڵدەری textbooks/ دابنێ. "
        "باشترە بۆ هەر پۆل و وانەیەک فۆڵدەری تایبەت هەبێت؛ "
        "وەک textbooks/grade-12/physics/."
    )

@dp.message(F.text == "📊 پێشکەوتن")
async def progress_button(message: Message):
    await message.answer("📊 بەشی پێشکەوتن لە قۆناغی داهاتوودا تەواو دەکرێت.")

@dp.message(F.text == "🌐 زمان")
async def language_button(message: Message):
    await message.answer("🌐 لەم قۆناغەدا وەڵامی مامۆستا بە کوردیی سۆرانییە. زمانی عەرەبی و ئینگلیزی لە قۆناغی داهاتوودا زیاد دەکرێن.")

@dp.message(F.text == "📝 دروستکردنی پرسیار")
async def question_button(message: Message):
    await message.answer("بابەت و پۆلەکەت بنووسە؛ بۆ نموونە: پۆلی ١٢، فیزیا، جووڵەی سووڕانەوە.")

@dp.message(F.text)
async def text_message(message: Message):
    text = (message.text or "").strip()
    if len(text) < 2:
        return
    await answer_question(message, text)

async def answer_question(message: Message, question: str):
    status = await message.answer("⏳ تکایە چاوەڕێ بکە، وانەکەت دەخوێنمەوە...")
    answer = await tutor_answer(question)
    await status.edit_text(answer[:4000])
    if message.from_user:
        await log_activity(message.from_user.id, "ask", question)

async def main():
    if not settings.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing. Configure it in the deployment environment.")
    await init_db()
    bot = Bot(token=settings.telegram_bot_token)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
