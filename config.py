import os
from dotenv import load_dotenv

load_dotenv()
print("✅ .env загружен!")

BOT_TOKEN = os.getenv("BOT_TOKEN")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or BOT_TOKEN
THE_CAT_API_KEY = os.getenv("THE_CAT_API_KEY")

