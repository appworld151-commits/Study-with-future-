import asyncio
import hmac
import logging
import os
import re
import tempfile
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from aiogram import Bot
from fastapi import FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app import ai, database, textbooks
from app.config import BASE_DIR, settings
from app.main import dp

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("study-with-future")

VERSION = "0.3.0"
WEB_DIR = BASE_DIR / "web"
CLIENT_ID_RE = re.compile(r"^[A-Za-z0-9-]{16,64}$")
BOT_STATE = {"status": "not_started", "last_error": None}


# ----------------------------- Telegram bot task -----------------------------

async def run_telegram_bot():
    """Poll Telegram inside the web process. One task only; restarts with backoff on crashes."""
    if not settings.telegram_bot_token:
        BOT_STATE["status"] = "disabled"
        logger.warning("TELEGRAM_BOT_TOKEN is not configured; web app runs without Telegram polling.")
        return
    delay = 5
    while True:
        bot = Bot(token=settings.telegram_bot_token)
        try:
            BOT_STATE["status"] = "running"
            logger.info("Starting Telegram bot polling.")
            # handle_signals=False: uvicorn owns the process signals.
            await dp.start_polling(bot, handle_signals=False)
            BOT_STATE["status"] = "stopped"
            return
        except asyncio.CancelledError:
            BOT_STATE["status"] = "stopped"
            raise
        except Exception as exc:
            BOT_STATE["status"] = "error"
            BOT_STATE["last_error"] = type(exc).__name__
            logger.error("Telegram polling crashed (%s); retrying in %ss", type(exc).__name__, delay)
        finally:
            with suppress(Exception):
                await bot.session.close()
        await asyncio.sleep(delay)
        delay = min(delay * 2, 120)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await database.init_db()
    except Exception:
        logger.exception("Database initialisation failed; progress features will be unavailable")
    bot_task = asyncio.create_task(run_telegram_bot(), name="telegram-bot")
    try:
        yield
    finally:
        with suppress(Exception):
            await dp.stop_polling()
        bot_task.cancel()
        with suppress(asyncio.CancelledError, Exception):
            await bot_task


app = FastAPI(title="Study with Future", version=VERSION, lifespan=lifespan,
              docs_url=None, redoc_url=None, openapi_url=None)


# ----------------------------- Security helpers -----------------------------

@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "same-origin")
    if not request.url.path.startswith("/files/"):
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
            "script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'",
        )
    return response


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s", request.url.path)
    return JSONResponse({"detail": "Internal server error"}, status_code=500)


@app.exception_handler(RequestValidationError)
async def invalid(request: Request, exc: RequestValidationError):
    return JSONResponse({"detail": "Invalid request"}, status_code=422)


_hits: dict[str, deque] = defaultdict(deque)


def rate_limit(request: Request, bucket: str, per_minute: int):
    fwd = request.headers.get("x-forwarded-for", "")
    ip = (fwd.split(",")[0].strip() if fwd else (request.client.host if request.client else "?"))
    key = f"{bucket}:{ip}"
    now = time.monotonic()
    q = _hits[key]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= per_minute:
        raise HTTPException(429, "Too many requests. Please wait a minute.")
    q.append(now)
    if len(_hits) > 5000:  # bound memory
        for k in [k for k, v in _hits.items() if not v or now - v[-1] > 60]:
            _hits.pop(k, None)


def require_admin(token: str | None):
    if not settings.admin_token:
        raise HTTPException(403, "Book management is disabled: ADMIN_TOKEN is not configured on the server.")
    if not token or not hmac.compare_digest(token.encode(), settings.admin_token.encode()):
        raise HTTPException(401, "Invalid admin token.")


def owner_from(client_id: str | None) -> str:
    if not client_id or not CLIENT_ID_RE.match(client_id):
        raise HTTPException(400, "Missing or invalid X-Client-Id header.")
    return f"web:{client_id}"


# ----------------------------- Health & books -----------------------------

@app.get("/api/health")
async def health():
    """Public, never reveals secrets: only booleans."""
    return {
        "status": "ok",
        "service": "study-with-future",
        "version": VERSION,
        "telegram_configured": bool(settings.telegram_bot_token),
        "telegram_polling": BOT_STATE["status"],
        "gemini_configured": bool(settings.gemini_api_key),
        "uploads_enabled": bool(settings.admin_token),
    }


@app.get("/api/books")
async def list_books():
    try:
        items = await asyncio.to_thread(textbooks.list_books)
    except Exception:
        logger.exception("Listing books failed")
        raise HTTPException(500, "Could not read the textbooks folder.")
    grades: dict[str, set] = {}
    for b in items:
        grades.setdefault(b["grade"], set()).add(b["subject"])
    return {
        "items": items,
        "count": len(items),
        "grades": {g: sorted(s) for g, s in sorted(grades.items())},
    }


@app.get("/files/{path:path}")
async def book_file(path: str, download: int = 0):
    target = textbooks.safe_path(path)
    if target is None:
        raise HTTPException(404, "Book not found")
    disposition = "attachment" if download else "inline"
    return FileResponse(target, media_type="application/pdf", filename=target.name,
                        content_disposition_type=disposition)


def _clean_filename(name: str) -> str:
    name = Path((name or "").replace("\\", "/")).name
    stem = re.sub(r"[^\w .()\-]", "_", Path(name).stem, flags=re.UNICODE).strip(" .") or "book"
    return stem[:120] + ".pdf"


@app.post("/api/books/upload")
async def upload_book(request: Request, grade: str = Form(...), subject: str = Form(...),
                      file: UploadFile = File(...), x_admin_token: str | None = Header(None)):
    require_admin(x_admin_token)
    rate_limit(request, "upload", 20)
    grade = re.sub(r"[\s_]+", "-", grade.strip().lower())
    subject = re.sub(r"[\s_]+", "-", subject.strip().lower())
    if not (textbooks.valid_slug(grade) and textbooks.valid_slug(subject)):
        raise HTTPException(400, "Grade and subject may only contain letters, digits and dashes (e.g. grade-12, physics).")
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(400, "Only .pdf files are accepted.")
    folder = textbooks.root() / grade / subject
    dest = folder / _clean_filename(file.filename)
    if dest.exists():
        raise HTTPException(409, "A book with this name already exists in that grade and subject.")
    limit = settings.max_upload_mb * 1024 * 1024
    folder.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=folder, suffix=".part")
    size = 0
    try:
        with os.fdopen(fd, "wb") as tmp:
            first = True
            while chunk := await file.read(1024 * 1024):
                if first:
                    if not textbooks.is_pdf_bytes(chunk):
                        raise HTTPException(400, "The file is not a valid PDF.")
                    first = False
                size += len(chunk)
                if size > limit:
                    raise HTTPException(413, f"File is larger than {settings.max_upload_mb} MB.")
                tmp.write(chunk)
            if size == 0:
                raise HTTPException(400, "The file is empty.")
        os.replace(tmp_name, dest)
    finally:
        with suppress(FileNotFoundError):
            os.unlink(tmp_name)
    logger.info("Book uploaded: %s/%s/%s (%d bytes)", grade, subject, dest.name, size)
    return {"ok": True, "path": dest.relative_to(textbooks.root()).as_posix(), "size_bytes": size}


@app.delete("/api/books/{path:path}")
async def delete_book(path: str, x_admin_token: str | None = Header(None)):
    require_admin(x_admin_token)
    target = textbooks.safe_path(path)
    if target is None:
        raise HTTPException(404, "Book not found")
    target.unlink()
    logger.info("Book deleted: %s", path)
    return {"ok": True}


# ----------------------------- AI tutor & quiz -----------------------------

class TutorRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    lang: str = "auto"
    grade: str = Field(default="", max_length=50)
    subject: str = Field(default="", max_length=50)


class QuizRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=200)
    lang: str = "ckb"
    grade: str = Field(default="", max_length=50)
    subject: str = Field(default="", max_length=50)
    count: int = Field(default=5, ge=1, le=10)


@app.post("/api/tutor")
async def tutor(body: TutorRequest, request: Request, x_client_id: str | None = Header(None)):
    rate_limit(request, "ai", settings.tutor_rate_per_minute)
    result = await ai.ask(body.question, body.lang, body.grade, body.subject)
    if x_client_id and CLIENT_ID_RE.match(x_client_id) and result["ok"]:
        with suppress(Exception):
            await database.add_event(f"web:{x_client_id}", "ask", body.question)
    status = 200 if result["ok"] else (503 if result["error"] in ("no_key", "auth") else 502)
    if result["error"] == "rate_limited":
        status = 429
    return JSONResponse(result, status_code=status)


@app.post("/api/quiz")
async def quiz(body: QuizRequest, request: Request):
    rate_limit(request, "ai", settings.tutor_rate_per_minute)
    result = await ai.make_quiz(body.topic, body.lang, body.grade, body.subject, body.count)
    status = 200 if result["ok"] else (503 if result["error"] in ("no_key", "auth") else 502)
    if result["error"] == "rate_limited":
        status = 429
    return JSONResponse(result, status_code=status)


# ----------------------------- Progress -----------------------------

class LessonRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=200)
    grade: str = Field(default="", max_length=50)
    subject: str = Field(default="", max_length=50)


class QuizResultRequest(BaseModel):
    topic: str = Field(default="", max_length=200)
    grade: str = Field(default="", max_length=50)
    subject: str = Field(default="", max_length=50)
    score: int = Field(ge=0, le=100)
    total: int = Field(ge=1, le=100)


@app.get("/api/progress")
async def get_progress(x_client_id: str | None = Header(None)):
    return await database.get_progress(owner_from(x_client_id))


@app.post("/api/progress/lesson")
async def add_lesson(body: LessonRequest, x_client_id: str | None = Header(None)):
    owner = owner_from(x_client_id)
    created = await database.mark_lesson(owner, body.grade, body.subject, body.topic.strip())
    return {"ok": True, "created": created}


@app.delete("/api/progress/lesson/{lesson_id}")
async def remove_lesson(lesson_id: int, x_client_id: str | None = Header(None)):
    await database.unmark_lesson(owner_from(x_client_id), lesson_id)
    return {"ok": True}


@app.post("/api/progress/quiz")
async def add_quiz(body: QuizResultRequest, x_client_id: str | None = Header(None)):
    if body.score > body.total:
        raise HTTPException(422, "score cannot exceed total")
    await database.save_quiz(owner_from(x_client_id), body.grade, body.subject, body.topic, body.score, body.total)
    return {"ok": True}


@app.api_route("/api/{rest:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def api_not_found(rest: str):
    raise HTTPException(404, "Not found")


# ----------------------------- Web app -----------------------------

@app.get("/manifest.webmanifest")
async def manifest():
    return FileResponse(WEB_DIR / "manifest.webmanifest", media_type="application/manifest+json")


@app.get("/sw.js")
async def service_worker():
    return FileResponse(WEB_DIR / "sw.js", media_type="application/javascript",
                        headers={"Cache-Control": "no-cache"})


@app.get("/")
async def home():
    index = WEB_DIR / "index.html"
    if not index.exists():
        raise HTTPException(404, "Web app is not installed")
    return FileResponse(index, headers={"Cache-Control": "no-cache"})


app.mount("/assets", StaticFiles(directory=WEB_DIR / "assets"), name="assets")
