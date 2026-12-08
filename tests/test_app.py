import io
import uuid

import pytest
from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas

from app import ai, textbooks
from app.web import app

ADMIN = {"X-Admin-Token": "test-admin-token"}


def make_pdf(text="Newton second law force equals mass times acceleration") -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(72, 720, text)
    c.save()
    return buf.getvalue()


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:  # runs lifespan: init_db, bot task (disabled: no token)
        yield c


def test_health_has_no_secrets(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and body["gemini_configured"] is False
    assert "test-admin-token" not in r.text


def test_homepage_and_assets(client):
    assert client.get("/").status_code == 200
    for p in ("/assets/app.js", "/assets/styles.css", "/manifest.webmanifest", "/sw.js"):
        assert client.get(p).status_code == 200, p
    assert "default-src 'self'" in client.get("/").headers["content-security-policy"]


def test_books_empty_then_upload_list_view_delete(client):
    assert client.get("/api/books").json()["count"] == 0
    files = {"file": ("Physics Book.pdf", make_pdf(), "application/pdf")}
    # auth
    assert client.post("/api/books/upload", data={"grade": "grade-12", "subject": "physics"}, files=files).status_code == 401
    r = client.post("/api/books/upload", data={"grade": "Grade 12", "subject": "physics"}, files=files, headers=ADMIN)
    assert r.status_code == 200, r.text
    path = r.json()["path"]
    assert path == "grade-12/physics/Physics Book.pdf"
    data = client.get("/api/books").json()
    assert data["count"] == 1 and data["grades"] == {"grade-12": ["physics"]}
    assert data["items"][0]["title"] == "Physics Book"
    pdf = client.get("/files/" + path)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF") and "inline" in pdf.headers["content-disposition"]
    assert "attachment" in client.get("/files/" + path + "?download=1").headers["content-disposition"]
    # duplicate
    assert client.post("/api/books/upload", data={"grade": "grade-12", "subject": "physics"}, files=files, headers=ADMIN).status_code == 409
    # search finds the content
    hits = textbooks.find_relevant("Newton acceleration")
    assert hits and hits[0]["page"] == 1
    assert client.delete("/api/books/" + path).status_code == 401
    assert client.delete("/api/books/" + path, headers=ADMIN).status_code == 200
    assert client.get("/api/books").json()["count"] == 0


def test_upload_validation(client):
    bad = {"file": ("fake.pdf", b"not a pdf at all", "application/pdf")}
    assert client.post("/api/books/upload", data={"grade": "grade-1", "subject": "x"}, files=bad, headers=ADMIN).status_code == 400
    txt = {"file": ("a.txt", make_pdf(), "text/plain")}
    assert client.post("/api/books/upload", data={"grade": "grade-1", "subject": "x"}, files=txt, headers=ADMIN).status_code == 400
    ok = {"file": ("a.pdf", make_pdf(), "application/pdf")}
    assert client.post("/api/books/upload", data={"grade": "../etc", "subject": "x"}, files=ok, headers=ADMIN).status_code == 400
    assert client.post("/api/books/upload", data={"grade": "g", "subject": "a/b"}, files=ok, headers=ADMIN).status_code == 400
    assert not list(textbooks.root().rglob("*.part"))


def test_path_traversal_blocked(client):
    for p in ("../../etc/passwd", "..%2f..%2fetc%2fpasswd", "%2e%2e/%2e%2e/etc/passwd", "grade-12/../../app/config.py"):
        assert client.get("/files/" + p).status_code == 404, p
    assert textbooks.safe_path("../config.py") is None
    assert textbooks.safe_path("/etc/passwd") is None


def test_tutor_without_key_is_clear_error(client):
    r = client.post("/api/tutor", json={"question": "What is force?", "lang": "en"})
    assert r.status_code == 503
    body = r.json()
    assert body["ok"] is False and body["error"] == "no_key" and "GEMINI_API_KEY" in body["answer"]
    r = client.post("/api/tutor", json={"question": "x"})
    assert r.status_code == 422
    assert client.post("/api/quiz", json={"topic": "forces"}).status_code == 503


def test_progress_flow(client):
    h = {"X-Client-Id": str(uuid.uuid4())}
    assert client.get("/api/progress").status_code == 400
    p = client.get("/api/progress", headers=h).json()
    assert p["totals"] == {"lessons_completed": 0, "quizzes_taken": 0, "questions_asked": 0, "quiz_accuracy_percent": None}
    assert client.post("/api/progress/lesson", json={"topic": "Newton laws"}, headers=h).json()["created"] is True
    assert client.post("/api/progress/lesson", json={"topic": "Newton laws"}, headers=h).json()["created"] is False
    client.post("/api/progress/quiz", json={"topic": "Newton", "score": 3, "total": 4}, headers=h)
    assert client.post("/api/progress/quiz", json={"score": 5, "total": 4}, headers=h).status_code == 422
    p = client.get("/api/progress", headers=h).json()
    assert p["totals"]["lessons_completed"] == 1 and p["totals"]["quiz_accuracy_percent"] == 75
    other = {"X-Client-Id": str(uuid.uuid4())}
    assert client.get("/api/progress", headers=other).json()["totals"]["lessons_completed"] == 0
    lid = p["lessons"][0]["id"]
    assert client.delete(f"/api/progress/lesson/{lid}", headers=other).status_code == 200  # other user: no effect
    assert client.get("/api/progress", headers=h).json()["totals"]["lessons_completed"] == 1
    client.delete(f"/api/progress/lesson/{lid}", headers=h)
    assert client.get("/api/progress", headers=h).json()["totals"]["lessons_completed"] == 0


def test_unknown_api_is_json_404(client):
    r = client.get("/api/nope")
    assert r.status_code == 404 and r.json()["detail"]


@pytest.mark.parametrize("msg,code", [
    ("429 RESOURCE_EXHAUSTED quota", "rate_limited"), ("403 PERMISSION_DENIED", "auth"),
    ("deadline exceeded", "timeout"), ("boom", "error"),
])
def test_ai_error_classification(msg, code):
    assert ai._classify(RuntimeError(msg)) == code


class _FakeModels:
    def __init__(self, exc=None, text="Step 1. ok"):
        self.exc, self.text, self.calls = exc, text, 0

    async def generate_content(self, **kw):
        self.calls += 1
        if self.exc:
            raise self.exc
        return type("R", (), {"text": self.text})()


@pytest.mark.asyncio
async def test_ai_ask_with_fake_client_caches_and_handles_errors(monkeypatch):
    models = _FakeModels()
    monkeypatch.setattr(ai, "_client", type("C", (), {"aio": type("A", (), {"models": models})()})())
    ai._CACHE.clear()
    r1 = await ai.ask("What is inertia?", "en")
    r2 = await ai.ask("what is  inertia?", "en")
    assert r1["ok"] and r2.get("cached") and models.calls == 1
    models.exc = RuntimeError("429 quota")
    r3 = await ai.ask("A brand new question", "ar")
    assert not r3["ok"] and r3["error"] == "rate_limited" and "الذكاء" in r3["answer"]
