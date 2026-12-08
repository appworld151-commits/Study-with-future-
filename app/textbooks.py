"""Textbook discovery, safe file access and cached text search.

Layout: <TEXTBOOKS_DIR>/<grade>/<subject>/<file>.pdf (deeper nesting and files placed
directly in a grade folder are also handled).
"""
import logging
import re
import threading
from pathlib import Path

from pypdf import PdfReader

from app.config import settings

logger = logging.getLogger("study-with-future.books")

_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,48}$")
_WORD_RE = re.compile(r"[\w\u0600-\u06FF]{3,}", re.UNICODE)
MAX_PAGES_INDEXED = 800

_index_lock = threading.Lock()
# path -> (mtime_ns, size, [ (page, text) ])
_page_cache: dict[str, tuple[int, int, list[tuple[int, str]]]] = {}


def root() -> Path:
    return Path(settings.textbooks_dir).resolve()


def safe_path(relative: str) -> Path | None:
    """Resolve a user supplied relative path to an existing PDF inside the root, else None."""
    if not relative or "\x00" in relative or relative.startswith(("/", "\\")):
        return None
    base = root()
    try:
        target = (base / relative).resolve()
        target.relative_to(base)
    except (ValueError, OSError):
        return None
    if target.suffix.lower() != ".pdf" or not target.is_file():
        return None
    return target


def valid_slug(value: str) -> bool:
    return bool(_SLUG_RE.match(value or ""))


def _pretty(name: str) -> str:
    return re.sub(r"[_\-]+", " ", name).strip() or name


def list_books() -> list[dict]:
    base = root()
    books: list[dict] = []
    if not base.is_dir():
        return books
    for pdf in sorted(base.rglob("*.pdf")):
        try:
            if not pdf.is_file() or pdf.is_symlink():
                continue
            rel = pdf.relative_to(base).as_posix()
            parts = rel.split("/")
            books.append({
                "title": _pretty(pdf.stem),
                "filename": pdf.name,
                "path": rel,
                "grade": parts[0] if len(parts) > 1 else "other",
                "subject": parts[1] if len(parts) > 2 else "general",
                "size_bytes": pdf.stat().st_size,
            })
        except (OSError, ValueError):
            logger.warning("Skipping unreadable book %s", pdf)
    return books


def _pages(path: Path) -> list[tuple[int, str]]:
    """Extract text per page once per file version; cached until the file changes."""
    key = str(path)
    try:
        st = path.stat()
    except OSError:
        return []
    with _index_lock:
        hit = _page_cache.get(key)
        if hit and hit[0] == st.st_mtime_ns and hit[1] == st.st_size:
            return hit[2]
    pages: list[tuple[int, str]] = []
    try:
        reader = PdfReader(str(path))
        for no, page in enumerate(reader.pages, start=1):
            if no > MAX_PAGES_INDEXED:
                break
            try:
                text = (page.extract_text() or "").strip()
            except Exception:
                continue
            if text:
                pages.append((no, text[:6000]))
    except Exception as exc:
        logger.warning("Could not read PDF %s: %s", path.name, exc)
    with _index_lock:
        _page_cache[key] = (st.st_mtime_ns, st.st_size, pages)
    return pages


def find_relevant(query: str, limit: int = 4, grade: str = "", subject: str = "") -> list[dict]:
    """Keyword search across textbooks. Blocking: call via asyncio.to_thread."""
    terms = {w.lower() for w in _WORD_RE.findall(query)}
    if not terms:
        return []
    scored = []
    for book in list_books():
        if grade and book["grade"] != grade:
            continue
        if subject and book["subject"] != subject:
            continue
        path = safe_path(book["path"])
        if not path:
            continue
        for page_no, text in _pages(path):
            body = text.lower()
            score = sum(body.count(t) for t in terms if t in body)
            if score:
                scored.append((score, {"file": book["filename"], "path": book["path"],
                                       "page": page_no, "text": text}))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [item for _, item in scored[:limit]]


def find_relevant_text(query: str, limit: int = 4) -> str:
    parts = [f"[book: {i['file']} | page: {i['page']}]\n{i['text']}" for i in find_relevant(query, limit)]
    return "\n\n---\n\n".join(parts)


def is_pdf_bytes(head: bytes) -> bool:
    return head[:5] == b"%PDF-"
