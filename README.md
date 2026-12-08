# 📚 Study with Future — Telegram Bot

A Telegram-only educational assistant for students. The bot uses aiogram, Gemini AI, PDF textbooks, and SQLite-based student progress.

## Features

- Sorani Kurdish welcome menu and student-friendly navigation.
- AI tutor powered by Gemini.
- Answers in Sorani Kurdish, Arabic, and English.
- PDF textbook discovery and delivery through Telegram.
- Textbook-based question answering with page references when relevant.
- AI-generated multiple-choice quizzes.
- Student language preferences.
- Student progress, completed lessons, quiz results, and activity tracking.

## Repository layout

```
app/
  ai.py
  config.py
  database.py
  main.py
  textbooks.py
textbooks/
  grade-12/
    physics/
    biology/
    chemistry/
    mathematics/
tests/
  test_bot.py
Procfile
requirements.txt
.env.example
```

## Railway deployment

Deploy this repository as a **worker**, not a website.

The Procfile starts the Telegram bot with:

```bash
python -m app.main
```

Configure these private Railway variables:

- `TELEGRAM_BOT_TOKEN` — required Telegram bot token.
- `GEMINI_API_KEY` — required for AI tutor and quiz generation.
- `GEMINI_MODEL` — optional; defaults to `gemini-2.5-flash`.
- `BOT_OWNER_ID` — optional owner Telegram user ID.
- `DATABASE_PATH` — optional; defaults to `data/study_with_future.db`.
- `TEXTBOOKS_DIR` — optional; defaults to `textbooks`.

Do not expose tokens or API keys in source code or commit them to GitHub.

### Important Railway settings

- Set the service start command to `python -m app.main` if Railway has an old custom command saved.
- Remove the old HTTP health-check path `/api/health`; this bot does not run an HTTP server.
- Run only one replica to avoid Telegram polling conflicts.
- Use a Railway volume if SQLite progress must persist across redeployments. Set `DATABASE_PATH` to a location on that volume.

## Add textbooks

Place PDF files in the matching directory, for example:

```
textbooks/grade-12/physics/
textbooks/grade-12/biology/
textbooks/grade-12/chemistry/
textbooks/grade-12/mathematics/
```

The Telegram bot discovers PDFs from these folders and lets students select and receive them. Keep uploaded textbook files in persistent storage if they must survive deployments.

## Run locally

1. Install Python 3.11 or newer.
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and fill in your private credentials.
4. Start the bot: `python -m app.main`.

## Tests

Install development dependencies with `pip install -r requirements-dev.txt`, then run `pytest`.

The project is a Telegram bot only. It does not include a website, FastAPI server, web dashboard, or PWA.
