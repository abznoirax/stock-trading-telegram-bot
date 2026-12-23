import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL") or os.getenv("DB_URI")
BOT_TOKEN = os.getenv("BOT_TOKEN")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL or DB_URI is not set!")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set!")

AUTHORIZED_USER_IDS = {
    int(user_id.strip())
    for user_id in os.getenv("AUTHORIZED_USER_IDS", "").split(",")
    if user_id.strip()
}