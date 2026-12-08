import asyncio
import logging
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from aiogram import Bot
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db
from app.main import dp

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("study-with-future")

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"
BOOKS_DIR = (BASE_DIR / settings.textbooks_dir).resolve()


async def run_telegram_bot():
    if not settings.telegram_bot_token:
        logger.warning("TELEGRAM_BOT_TOKEN is not configured; web app will run without Telegram polling.")
        return

    await init_db()
    bot = Bot(token=settings.telegram_bot_token)
    try:
        logger.info("Starting Study with Future Telegram bot polling.")
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    bot_task = asyncio.create_task(run_telegram_bot(), name="telegram-bot")
    try:
        yield
    finally:
        bot_task.cancel()
        with suppress(asyncio.CancelledError):
            await bot_task


app = FastAPI(title="Study with Future", version="0.2.0", lifespan=lifespan)
app.mount("/assets", StaticFiles(directory=WEB_DIR / "assets"), name="assets")


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "service": "study-with-future",
        "version": "0.2.0",
        "telegram_configured": bool(settings.telegram_bot_token),
    }


@app.get("/api/books")
async def list_books():
    books = []
    if BOOKS_DIR.exists():
        for pdf in BOOKS_DIR.rglob("*.pdf"):
            try:
                relative = pdf.relative_to(BOOKS_DIR).as_posix()
                parts = relative.split("/")
                books.append({
                    "title": pdf.stem,
                    "path": relative,
                    "grade": parts[0] if len(parts) > 1 else "other",
                    "subject": parts[1] if len(parts) > 2 else "general",
                    "size_bytes": pdf.stat().st_size,
                })
            except OSError:
                continue
    return {"items": books, "count": len(books)}


@app.get("/manifest.webmanifest")
async def manifest():
    return FileResponse(WEB_DIR / "manifest.webmanifest", media_type="application/manifest+json")


@app.get("/sw.js")
async def service_worker():
    return FileResponse(WEB_DIR / "sw.js", media_type="application/javascript")


@app.get("/")
async def home():
    index = WEB_DIR / "index.html"
    if not index.exists():
        raise HTTPException(status_code=404, detail="Web app is not installed")
    return FileResponse(index)
