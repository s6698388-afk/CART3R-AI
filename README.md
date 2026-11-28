# CART3R AI

Telegram bot for Uzbek/Russian translation and conversation.

## Environment variables
Set these securely in your hosting provider:
- `TELEGRAM_BOT_TOKEN`
- `OPENAI_API_KEY`
- `OPENAI_MODEL` (optional; defaults to `gpt-4.1-mini`)

Never upload `.env` or share tokens publicly.

## Run
```bash
pip install -r requirements.txt
python bot.py
```

The bot keeps a short conversation history in memory; it resets when the process restarts.
