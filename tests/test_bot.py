from unittest.mock import AsyncMock, MagicMock

import pytest

from app import database, main as bot


def fake_message(text="", uid=4242):
    m = MagicMock()
    m.text = text
    m.from_user = MagicMock(id=uid, full_name="Test Student")
    m.answer = AsyncMock(return_value=MagicMock(edit_text=AsyncMock(), answer=AsyncMock(), delete=AsyncMock()))
    return m


@pytest.fixture(autouse=True)
async def db():
    await database.init_db()


async def test_start_registers_and_shows_menu():
    m = fake_message("/start")
    await bot.start(m)
    assert m.answer.await_args.kwargs["reply_markup"] is not None
    assert await database.get_language(4242) == "ckb"


async def test_language_roundtrip_and_progress_button():
    await database.set_language(4242, "ar")
    assert await database.get_language(4242) == "ar"
    m = fake_message("📊 پێشکەوتن")
    await bot.progress_button(m)
    assert "پرسیارە کراوەکان" in m.answer.await_args.args[0]


async def test_done_command_and_books_empty():
    m = fake_message("/done Newton laws")
    await bot.done_command(m)
    assert "✅" in m.answer.await_args.args[0]
    m = fake_message("/books")
    await bot.books_button(m)
    assert m.answer.await_count == 1


async def test_question_without_key_shows_clear_error():
    m = fake_message("hello there")
    await bot.text_message(m)
    status = m.answer.return_value
    sent = status.edit_text.await_args.args[0]
    assert "GEMINI_API_KEY" in sent or "AI" in sent
