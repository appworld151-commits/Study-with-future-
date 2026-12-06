# 📚 Study with Future

Telegram study assistant for school students, with an initial focus on Grade 12.

## Current first-stage features
- Telegram bot built with aiogram 3.
- Sorani Kurdish welcome menu and question flow.
- Gemini-powered tutor responses.
- Basic PDF textbook text extraction and keyword-based page retrieval.
- SQLite student registration and activity logging.
- Railway worker entry point.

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
  grade-11/
  grade-10/
assets/
requirements.txt
Procfile
.env.example
```

## Run locally
1. Install Python 3.11 or newer.
2. Create a virtual environment and run `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and fill in your Telegram bot token and Gemini API key.
4. Add legally usable PDF textbooks under `textbooks/`.
5. Run `python -m app.main`.

Never commit real API keys, bot tokens, or student private data.

## Railway
- Connect this GitHub repository.
- Add `TELEGRAM_BOT_TOKEN` and `GEMINI_API_KEY` as Railway variables.
- Deploy using the included Procfile.

## Roadmap
Interactive exams, question banks, multilingual UI, voice tutor, document generation, custom branded exports, admin tools, and progress analytics are planned for later stages. They are not yet implemented in this initial scaffold.
