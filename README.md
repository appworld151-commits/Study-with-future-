# 📚 Study with Future

A learning platform for students. The repository currently contains the original Telegram tutor scaffold and the first responsive web/PWA foundation.

## Current implementation

### Web foundation
- FastAPI application served by Uvicorn.
- Responsive Sorani Kurdish RTL dashboard.
- Health endpoint: `/api/health`.
- Textbook listing endpoint: `/api/books` (lists PDF files found under `TEXTBOOKS_DIR`).
- PWA manifest and service worker for caching the app shell after its first successful online load.
- Static assets are served locally by the application; no CDN is required.

### Existing Telegram bot
- aiogram 3 bot with Sorani welcome menu and question flow.
- Gemini-powered tutor.
- Basic PDF text extraction and keyword-based retrieval.
- SQLite student registration and activity logging.

## Repository layout

```
app/
  ai.py
  config.py
  database.py
  main.py
  textbooks.py
  web.py
web/
  index.html
  manifest.webmanifest
  sw.js
  assets/
    app.js
    styles.css
textbooks/
  grade-12/
    physics/
    biology/
    chemistry/
    mathematics/
requirements.txt
Procfile
.env.example
```

## Deploy the web app to Railway

1. Create a Railway project and deploy this GitHub repository.
2. The included Procfile starts the web service using Uvicorn.
3. Add these Railway variables:
   - `GEMINI_API_KEY` (needed later for AI features; keep it private)
   - `GEMINI_MODEL` (optional; defaults to `gemini-2.5-flash`)
   - `TEXTBOOKS_DIR` (optional; defaults to `textbooks`)
4. Railway provides `PORT` automatically.
5. After deployment, open the generated public domain. Check `/api/health` to confirm the service is responding.

## Keep the Telegram bot running separately

The Procfile now starts the web app. If you also want the Telegram bot online, create a second Railway service from the same repository and set its custom start command to:

```bash
python -m app.main
```

Set `TELEGRAM_BOT_TOKEN` and `GEMINI_API_KEY` as private variables on that bot service.

## Run locally

1. Install Python 3.11 or newer.
2. Create a virtual environment and install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and fill in the secrets you need.
4. Run the web app: `uvicorn app.web:app --reload`.
5. Open `http://127.0.0.1:8000`.

To run the Telegram bot locally instead, use `python -m app.main`.

## Important current limitations

This is the first web foundation, not the completed student platform. Login/registration, PostgreSQL-backed student accounts, role-based admin tools, AI chat API, exam engine, progress analytics, and managed cloud file storage are not implemented yet. The existing student/activity storage is SQLite; do not treat it as a production multi-user cloud database without adding persistent storage and migrating to PostgreSQL.

The service worker caches the app shell after the first online visit. The live API and AI tutor still require an internet connection and a running server.

Never commit real API keys, bot tokens, or student private data.


## Version 0.3 notes

- Library: PDFs are discovered under `TEXTBOOKS_DIR/<grade>/<subject>/*.pdf`. The repo ships no PDFs, so the library is empty until you add some (commit them, or upload from the site with `ADMIN_TOKEN` set). Railway's filesystem is ephemeral: uploaded books and the SQLite database are lost on redeploy unless a volume is mounted and `TEXTBOOKS_DIR`/`DATABASE_PATH` point into it.
- Tutor: Gemini via `GEMINI_API_KEY`, Sorani/Arabic/English, textbook context, response cache, clear error messages.
- Progress: lessons, quiz results and activity stored in SQLite (web progress is per browser; Telegram progress per Telegram user).
- Tests: `pip install -r requirements-dev.txt && pytest`.
