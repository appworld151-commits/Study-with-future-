import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    bot_owner_id: int = int(os.getenv("BOT_OWNER_ID", "0") or "0")
    database_path: str = os.getenv("DATABASE_PATH", "data/study_with_future.db")
    textbooks_dir: str = os.getenv("TEXTBOOKS_DIR", "textbooks")

settings = Settings()
