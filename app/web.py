from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.config import settings

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"
BOOKS_DIR = (BASE_DIR / settings.textbooks_dir).resolve()

app = FastAPI(title="Study with Future API", version="0.1.1")
app.mount("/assets", StaticFiles(directory=WEB_DIR / "assets"), name="assets")

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "study-with-future", "version": "0.1.1"}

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
