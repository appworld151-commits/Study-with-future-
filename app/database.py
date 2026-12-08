from pathlib import Path
import aiosqlite
from app.config import settings

async def init_db() -> None:
    Path(settings.database_path).parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS students (
                user_id INTEGER PRIMARY KEY,
                display_name TEXT,
                language TEXT DEFAULT 'ckb',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                details TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS lessons_done (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner TEXT NOT NULL,
                grade TEXT DEFAULT '',
                subject TEXT DEFAULT '',
                topic TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(owner, grade, subject, topic)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS quiz_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner TEXT NOT NULL,
                grade TEXT DEFAULT '',
                subject TEXT DEFAULT '',
                topic TEXT DEFAULT '',
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner TEXT NOT NULL,
                kind TEXT NOT NULL,
                detail TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("CREATE INDEX IF NOT EXISTS idx_events_owner ON events(owner)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_lessons_owner ON lessons_done(owner)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_quiz_owner ON quiz_results(owner)")
        await db.commit()

async def register_student(user_id: int, display_name: str) -> None:
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute(
            "INSERT INTO students(user_id, display_name) VALUES(?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET display_name=excluded.display_name",
            (user_id, display_name),
        )
        await db.commit()

async def log_activity(user_id: int, action: str, details: str = "") -> None:
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute(
            "INSERT INTO activity(user_id, action, details) VALUES(?, ?, ?)",
            (user_id, action, details[:500]),
        )
        await db.commit()


# ---- Student progress (owner is "tg:<telegram id>" or "web:<client id>") ----

async def add_event(owner: str, kind: str, detail: str = "") -> None:
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute("INSERT INTO events(owner, kind, detail) VALUES(?, ?, ?)",
                         (owner, kind, detail[:500]))
        await db.commit()

async def mark_lesson(owner: str, grade: str, subject: str, topic: str) -> bool:
    """Returns True if newly recorded, False if it was already completed."""
    async with aiosqlite.connect(settings.database_path) as db:
        cur = await db.execute(
            "INSERT OR IGNORE INTO lessons_done(owner, grade, subject, topic) VALUES(?, ?, ?, ?)",
            (owner, grade[:50], subject[:50], topic[:200]),
        )
        await db.commit()
        return cur.rowcount > 0

async def unmark_lesson(owner: str, lesson_id: int) -> None:
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute("DELETE FROM lessons_done WHERE id=? AND owner=?", (lesson_id, owner))
        await db.commit()

async def save_quiz(owner: str, grade: str, subject: str, topic: str, score: int, total: int) -> None:
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute(
            "INSERT INTO quiz_results(owner, grade, subject, topic, score, total) VALUES(?, ?, ?, ?, ?, ?)",
            (owner, grade[:50], subject[:50], topic[:200], score, total),
        )
        await db.commit()

async def get_progress(owner: str) -> dict:
    async with aiosqlite.connect(settings.database_path) as db:
        db.row_factory = aiosqlite.Row
        lessons = [dict(r) for r in await (await db.execute(
            "SELECT id, grade, subject, topic, created_at FROM lessons_done WHERE owner=? ORDER BY id DESC LIMIT 200",
            (owner,))).fetchall()]
        quizzes = [dict(r) for r in await (await db.execute(
            "SELECT grade, subject, topic, score, total, created_at FROM quiz_results WHERE owner=? ORDER BY id DESC LIMIT 100",
            (owner,))).fetchall()]
        asked = (await (await db.execute(
            "SELECT COUNT(*) FROM events WHERE owner=? AND kind='ask'", (owner,))).fetchone())[0]
        if owner.startswith("tg:") and owner[3:].isdigit():
            legacy = (await (await db.execute(
                "SELECT COUNT(*) FROM activity WHERE user_id=? AND action='ask'", (int(owner[3:]),))).fetchone())[0]
            asked += legacy
        recent = [dict(r) for r in await (await db.execute(
            "SELECT kind, detail, created_at FROM events WHERE owner=? ORDER BY id DESC LIMIT 15",
            (owner,))).fetchall()]
    total_q = sum(q["total"] for q in quizzes)
    total_s = sum(q["score"] for q in quizzes)
    return {
        "lessons": lessons,
        "quizzes": quizzes,
        "recent": recent,
        "totals": {
            "lessons_completed": len(lessons),
            "quizzes_taken": len(quizzes),
            "questions_asked": asked,
            "quiz_accuracy_percent": round(100 * total_s / total_q) if total_q else None,
        },
    }


async def get_language(user_id: int) -> str:
    async with aiosqlite.connect(settings.database_path) as db:
        row = await (await db.execute("SELECT language FROM students WHERE user_id=?", (user_id,))).fetchone()
    return row[0] if row and row[0] in ("ckb", "ar", "en") else "ckb"

async def set_language(user_id: int, language: str) -> None:
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute(
            "INSERT INTO students(user_id, display_name, language) VALUES(?, '', ?) "
            "ON CONFLICT(user_id) DO UPDATE SET language=excluded.language",
            (user_id, language),
        )
        await db.commit()
