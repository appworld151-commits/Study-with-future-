import os
import tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp(prefix="swf-test-")
os.environ["TEXTBOOKS_DIR"] = str(Path(_tmp) / "textbooks")
os.environ["DATABASE_PATH"] = str(Path(_tmp) / "db" / "test.db")
os.environ["ADMIN_TOKEN"] = "test-admin-token"
os.environ["TELEGRAM_BOT_TOKEN"] = ""
os.environ["GEMINI_API_KEY"] = ""
os.environ["TUTOR_RATE_PER_MINUTE"] = "1000"
