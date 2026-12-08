import logging
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


def _read_int(name: str, default: int = 0) -> int:
    raw = os.getenv(name, str(default)).strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        logger.warning("Ignoring invalid integer value for %s", name)
        return default


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "").strip()
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
    bot_owner_id: int = _read_int("BOT_OWNER_ID")
    database_path: str = os.getenv("DATABASE_PATH", "data/study_with_future.db").strip()
    textbooks_dir: str = os.getenv("TEXTBOOKS_DIR", "textbooks").strip() or "textbooks"


settings = Settings()
