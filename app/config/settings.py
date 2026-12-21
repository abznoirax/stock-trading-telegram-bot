import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DB_URI")
BOT_TOKEN = os.getenv("BOT_TOKEN")


if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not set!")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set!")