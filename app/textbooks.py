from functools import lru_cache
from pathlib import Path
import logging

from pypdf import PdfReader

from app.config import settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=256)
def _cached_pdf_chunks(path_string: str, modified_ns: int, file_size: int) -> tuple[dict, ...]:
    path = Path(path_string)
    chunks = []
    try:
        reader = PdfReader(str(path))
        for page_no, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                chunks.append({
                    "file": path.name,
                    "page": page_no,
                    "text": text[:7000],
                })
    except Exception:
        logger.exception("Could not extract text from PDF: %s", path.name)
    return tuple(chunks)


def _pdf_chunks(path: Path) -> tuple[dict, ...]:
    try:
        stat = path.stat()
    except OSError:
        return ()
    return _cached_pdf_chunks(str(path.resolve()), stat.st_mtime_ns, stat.st_size)


def find_relevant_text(query: str, limit: int = 5) -> str:
    root = Path(settings.textbooks_dir).expanduser()
    if not root.is_absolute():
        root = Path(__file__).resolve().parent.parent / root
    if not root.is_dir():
        return ""

    terms = {word.casefold() for word in query.split() if len(word) > 2}
    if not terms:
        return ""

    scored = []
    for pdf in root.rglob("*.pdf"):
        for chunk in _pdf_chunks(pdf):
            body = chunk["text"].casefold()
            score = sum(body.count(term) for term in terms)
            if score:
                scored.append((score, chunk))

    scored.sort(key=lambda item: item[0], reverse=True)
    parts = [
        f"[کتێب: {item['file']} | لاپەڕە: {item['page']}]\n{item['text']}"
        for _, item in scored[:max(1, limit)]
    ]
    return "\n\n---\n\n".join(parts)
