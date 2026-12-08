import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, "") or default)
    except ValueError:
        return default


def _path(value: str) -> Path:
    p = Path(value)
    return p if p.is_absolute() else (BASE_DIR / p)


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    bot_owner_id: int = _int("BOT_OWNER_ID", 0)
    database_path: str = str(_path(os.getenv("DATABASE_PATH", "data/study_with_future.db")))
    textbooks_dir: str = str(_path(os.getenv("TEXTBOOKS_DIR", "textbooks")))
    # Optional. When empty, uploading/deleting books through the API is disabled.
    admin_token: str = os.getenv("ADMIN_TOKEN", "")
    max_upload_mb: int = _int("MAX_UPLOAD_MB", 60)
    tutor_rate_per_minute: int = _int("TUTOR_RATE_PER_MINUTE", 10)


settings = Settings()
