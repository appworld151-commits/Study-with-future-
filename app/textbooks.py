from pathlib import Path
from pypdf import PdfReader
from app.config import settings

def _pdf_chunks(path: Path) -> list[dict]:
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
        return []
    return chunks

def find_relevant_text(query: str, limit: int = 5) -> str:
    root = Path(settings.textbooks_dir)
    if not root.exists():
        return ""
    terms = {w.lower() for w in query.split() if len(w) > 2}
    scored = []
    for pdf in root.rglob("*.pdf"):
        for chunk in _pdf_chunks(pdf):
            body = chunk["text"].lower()
            score = sum(1 for term in terms if term in body)
            if score:
                scored.append((score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    parts = []
    for _, item in scored[:limit]:
        parts.append(
            f"[کتێب: {item['file']} | لاپەڕە: {item['page']}]\n{item['text']}"
        )
    return "\n\n---\n\n".join(parts)
