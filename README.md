# Guardian-484: The AI Agency Blueprint Telegram bot

Bot: https://t.me/TheAiAgencyBlueprint_bot

## Run
```
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN=...   # never commit this
export OWNER_CHAT_ID=...        # optional: get lead alerts
python -m bot.main
```

Commands: `/start` (menu + FAQ), `/apply` (lead capture), `/cancel`.
Leads are appended to `leads.jsonl` (git-ignored).
