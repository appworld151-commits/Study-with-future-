# 📚 Study with Future

A Sorani Kurdish RTL learning platform with a Telegram tutor and a responsive web/PWA dashboard. The web server and Telegram bot run together in one Railway service.

## Features

- FastAPI web app and health endpoint at `/api/health`.
- Responsive Sorani Kurdish RTL dashboard.
- PDF library: scans `TEXTBOOKS_DIR`, lists books, and serves PDFs inline.
- Gemini-powered AI tutor at `/api/tutor`.
- Telegram bot powered by aiogram 3.
- SQLite student registration and activity logging.
- Basic PDF text extraction with a small in-process cache.
- PWA app-shell caching. API responses and PDFs are not cached.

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

## Railway deployment (one service)

The included `Procfile` starts Uvicorn with `app.web:app`. FastAPI starts the Telegram polling task in its lifespan, so the website and bot share the same Railway service.

Set these variables in Railway:

- `TELEGRAM_BOT_TOKEN`: Telegram bot token.
- `GEMINI_API_KEY`: Gemini API key for AI answers.
- `GEMINI_MODEL`: optional; defaults to `gemini-2.5-flash`.
- `DATABASE_PATH`: optional; defaults to `data/study_with_future.db`.
- `TEXTBOOKS_DIR`: optional; defaults to `textbooks`.

Railway supplies `PORT`. Set the health check path to `/api/health`. Keep one running replica for this combined polling setup; multiple replicas would start multiple Telegram pollers for the same bot token.

**Important:** Railway's local filesystem may be ephemeral. Use a Railway volume mounted at the directory containing `DATABASE_PATH` if SQLite student/activity records must survive redeploys. Uploaded textbooks must also be present in the deployed filesystem or a persistent mounted volume.

## Add textbooks

Place PDF files in folders such as:

```
textbooks/
  grade-12/
    physics/
      physics-grade-12.pdf
    biology/
      biology-grade-12.pdf
```

The app scans subfolders automatically. After adding or replacing PDFs in the deployment environment, redeploy or restart the service.

## Run locally

1. Use Python 3.11 or newer.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and set the tokens you need.
5. Run `uvicorn app.web:app --host 0.0.0.0 --port 8000`.
6. Open `http://127.0.0.1:8000`.

To run only the Telegram bot for local development, use `python -m app.main` (do not run this alongside the web app with the same token).

## Current limitations

- Student progress in the web UI is not yet a complete account-based feature.
- Web login, admin roles, exam engine, and per-student analytics are not implemented.
- SQLite is suitable for this starter deployment but is not a substitute for a managed multi-user database at larger scale.
- AI answers require a valid Gemini key. The app must not expose API keys in browser code.
- PDF text extraction works only for PDFs with selectable text; scanned PDFs need OCR, which is not included.

Never commit real API keys, bot tokens, or student private data.
