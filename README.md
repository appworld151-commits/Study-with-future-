# Study with Future — Telegram Bot

Telegram-only AI learning assistant for **Grade 12 Scientific, Kurdistan Region**.

## Included features

- Sorani Kurdish, Arabic and English interface.
- Gemini AI tutor; textbook-grounded answers with source filename/page when matching text exists.
- Grade 12 PDF library and book delivery in Telegram.
- Per-student study selection: subject → chapter → lesson/topic → question.
- AI quiz and Telegram Quiz Poll wizard: subject → chapter → lesson/topic → question count → difficulty.
- Group trigger: `Mirai` / `میرای`; ordinary group chat is ignored.
- Student progress, completed lessons, quiz activity and language preference.
- Owner-only `/admin` overview.

## Textbook folders — upload your PDFs here

```
textbooks/grade-12/
  physics/
  chemistry/
  biology/
  mathematics/
  english/
  arabic/
  kurdish/
  islamic-education/
```

Use the lowercase folder names exactly as shown. Keep the original PDF filename descriptive. GitHub's normal browser uploader has a 25 MB per-file limit; compress/split files larger than that or use Git LFS / external object storage. Do not upload a ZIP if the bot needs to search the individual PDFs. Scanned/image-only PDFs need OCR before their text can be searched.

## Railway deployment

Deploy as a **worker**. Use one replica only.

Start command: `python -m app.main`

Set these private Railway Variables:
- `TELEGRAM_BOT_TOKEN` — required.
- `GEMINI_API_KEY` — required for AI and quiz generation.
- `GEMINI_MODEL` — optional; default `gemini-2.5-flash`.
- `BOT_OWNER_ID` — optional numeric Telegram user ID for `/admin`.
- `DATABASE_PATH` — optional; default `data/study_with_future.db`.
- `TEXTBOOKS_DIR` — optional; default `textbooks`.

If Railway has an old custom command, replace it with `python -m app.main`. Remove the old HTTP health check `/api/health`; this is not a website and does not run an HTTP server. Use a Railway Volume mounted at `/data` and set `DATABASE_PATH=/data/study_with_future.db` if progress must persist after redeploys. GitHub-committed PDFs are included with deployments; files uploaded only to an ephemeral running container are not persistent.

### Telegram group setup

To receive ordinary group text such as `Mirai`, open BotFather → bot settings → Group Privacy and disable privacy for this bot. Otherwise, Telegram may only deliver commands, mentions, and replies to it. Add the bot to the group and allow it to send messages and polls. The bot only responds in groups when explicitly triggered.

## Local setup

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m app.main
```

Never commit real API keys, bot tokens, student private data, or production database files.

## Limitations to know

- Polls are Telegram quiz polls with four choices and one correct answer.
- Chapter and lesson names are entered by the student; PDF contents are searched for relevant passages.
- The current per-user wizard state is in process memory. Run a single replica; state resets on restart. SQLite persistence requires a Railway Volume.
- For large-scale multi-replica deployment, move conversation state and progress to Redis/PostgreSQL.
