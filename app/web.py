import asyncio
import logging
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from urllib.parse import quote

from aiogram import Bot
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.config import settings
from app.database import init_db
from app.main import dp
from app.ai import tutor_answer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("study-with-future")

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"
BOOKS_DIR = Path(settings.textbooks_dir).expanduser()
if not BOOKS_DIR.is_absolute():
    BOOKS_DIR = BASE_DIR / BOOKS_DIR
BOOKS_DIR = BOOKS_DIR.resolve()


async def run_telegram_bot():
    if not settings.telegram_bot_token:
        logger.warning("TELEGRAM_BOT_TOKEN is not configured; web app will run without Telegram polling.")
        return
    bot = Bot(token=settings.telegram_bot_token)
    try:
        logger.info("Starting Study with Future Telegram bot polling.")
        await dp.start_polling(bot)
    except asyncio.CancelledError:
        raise
    except Exception:
        logger.exception("Telegram polling stopped unexpectedly")
    finally:
        await bot.session.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    bot_task = asyncio.create_task(run_telegram_bot(), name="telegram-bot")
    try:
        yield
    finally:
        bot_task.cancel()
        with suppress(asyncio.CancelledError):
            await bot_task


app = FastAPI(title="Study with Future", version="0.3.1", lifespan=lifespan)
app.mount("/assets", StaticFiles(directory=WEB_DIR / "assets"), name="assets")


class TutorRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    language: str = Field(default="Sorani Kurdish", max_length=40)


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "service": "study-with-future",
        "version": "0.3.1",
        "telegram_configured": bool(settings.telegram_bot_token),
        "gemini_configured": bool(settings.gemini_api_key),
    }


@app.get("/api/books")
async def list_books():
    books = []
    if BOOKS_DIR.is_dir():
        for pdf in BOOKS_DIR.rglob("*.pdf"):
            try:
                relative = pdf.relative_to(BOOKS_DIR).as_posix()
                parts = relative.split("/")
                books.append({
                    "title": pdf.stem,
                    "path": relative,
                    "url": "/api/books/file/" + quote(relative, safe="/"),
                    "grade": parts[0] if len(parts) > 1 else "other",
                    "subject": parts[1] if len(parts) > 2 else "general",
                    "size_bytes": pdf.stat().st_size,
                })
            except OSError:
                logger.warning("Skipping inaccessible PDF: %s", pdf)
    books.sort(key=lambda item: (item["grade"], item["subject"], item["title"].casefold()))
    return {"items": books, "count": len(books)}


@app.get("/api/books/file/{book_path:path}")
async def get_book(book_path: str):
    candidate = (BOOKS_DIR / book_path).resolve()
    try:
        candidate.relative_to(BOOKS_DIR)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid book path")
    if candidate.suffix.casefold() != ".pdf" or not candidate.is_file():
        raise HTTPException(status_code=404, detail="Book not found")
    return FileResponse(candidate, media_type="application/pdf", headers={"Content-Disposition": "inline"})


@app.post("/api/tutor")
async def ask_tutor(payload: TutorRequest):
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question cannot be empty")
    answer = await tutor_answer(question, payload.language)
    return {"answer": answer}


@app.get("/manifest.webmanifest")
async def manifest():
    return FileResponse(WEB_DIR / "manifest.webmanifest", media_type="application/manifest+json")


@app.get("/sw.js")
async def service_worker():
    return FileResponse(WEB_DIR / "sw.js", media_type="application/javascript")


@app.get("/")
async def home():
    index = WEB_DIR / "index.html"
    if not index.is_file():
        raise HTTPException(status_code=404, detail="Web app is not installed")
    return FileResponse(index)
