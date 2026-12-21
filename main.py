
import telebot
import os
import secrets

from dotenv import load_dotenv
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_USERNAME = os.getenv("BOT_USERNAME")
BOT_PASSWORD = os.getenv("BOT_PASSWORD")

if not all([BOT_TOKEN, BOT_USERNAME, BOT_PASSWORD]):
    raise ValueError("Missing environment variables!")

bot = telebot.TeleBot(BOT_TOKEN)

# Temporary user states
user_states = {}


# =========================
# Keyboards
# =========================

def main_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=2)

    keyboard.add(
        InlineKeyboardButton("👤 My Profile", callback_data="profile"),
        InlineKeyboardButton("📊 Dashboard", callback_data="dashboard")
    )

    keyboard.add(
        InlineKeyboardButton("⚙️ Settings", callback_data="settings"),
        InlineKeyboardButton("❓ Help", callback_data="help")
    )

    keyboard.add(
        InlineKeyboardButton("🚪 Logout", callback_data="logout")
    )

    return keyboard


def login_keyboard():
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton("🔐 Login", callback_data="login")
    )
    return keyboard


# =========================
# Start
# =========================

@bot.message_handler(commands=["start"])
def start(message):

    user_states.pop(message.from_user.id, None)

    welcome_text = """
✨ <b>WELCOME TO TRADING BOT</b>

━━━━━━━━━━━━━━━━━━

👋 Hello! Welcome to our platform.

🔐 Please login to access your dashboard.

━━━━━━━━━━━━━━━━━━

Choose an option below:
"""

    bot.send_message(
        message.chat.id,
        welcome_text,
        parse_mode="HTML",
        reply_markup=login_keyboard()
    )


# =========================
# Login Process
# =========================

@bot.callback_query_handler(func=lambda call: call.data == "login")
def login(call):

    user_id = call.from_user.id

    user_states[user_id] = {"step": "username"}

    bot.answer_callback_query(call.id)

    bot.send_message(
        call.message.chat.id,
        "👤 <b>Step 1/2: Enter your username</b>",
        parse_mode="HTML"
    )


@bot.message_handler(commands=["cancel"])
def cancel(message):

    user_states.pop(message.from_user.id, None)

    bot.send_message(
        message.chat.id,
        "❌ Login cancelled.",
        reply_markup=login_keyboard()
    )


@bot.message_handler(func=lambda message: message.from_user.id in user_states)
def handle_login(message):

    user_id = message.from_user.id
    state = user_states[user_id]

    # Step 1: Username
    if state["step"] == "username":

        username = message.text.strip()

        state["username"] = username
        state["step"] = "password"

        bot.send_message(
            message.chat.id,
            "🔑 <b>Step 2/2: Enter your password</b>\n\n"
            "Send /cancel to cancel login.",
            parse_mode="HTML"
        )

    # Step 2: Password
    elif state["step"] == "password":

        password = message.text.strip()

        # Best effort: delete password message
        try:
            bot.delete_message(
                message.chat.id,
                message.message_id
            )
        except Exception:
            pass

        username = state["username"]

        # Validate credentials
        username_valid = secrets.compare_digest(
            username,
            BOT_USERNAME
        )

        password_valid = secrets.compare_digest(
            password,
            BOT_PASSWORD
        )

        user_states.pop(user_id, None)

        if username_valid and password_valid:

            bot.send_message(
                message.chat.id,
                """
✅ <b>Authentication Successful!</b>

━━━━━━━━━━━━━━━━━━

🎉 Welcome to your dashboard.

You are now logged in.
""",
                parse_mode="HTML",
                reply_markup=main_keyboard()
            )

        else:

            bot.send_message(
                message.chat.id,
                """
❌ <b>Authentication Failed!</b>

Invalid username or password.

Please try again.
""",
                parse_mode="HTML",
                reply_markup=login_keyboard()
            )


# =========================
# Dashboard
# =========================

@bot.callback_query_handler(func=lambda call: call.data in [
    "profile", "dashboard", "settings", "help", "logout"
])
def handle_menu(call):

    bot.answer_callback_query(call.id)

    if call.data == "profile":

        bot.send_message(
            call.message.chat.id,
            f"👤 Your Telegram ID: <code>{call.from_user.id}</code>",
            parse_mode="HTML"
        )

    elif call.data == "dashboard":

        bot.send_message(
            call.message.chat.id,
            "📊 <b>Dashboard</b>\n\nWelcome to your dashboard!",
            parse_mode="HTML"
        )

    elif call.data == "settings":

        bot.send_message(
            call.message.chat.id,
            "⚙️ Settings are coming soon!"
        )

    elif call.data == "help":

        bot.send_message(
            call.message.chat.id,
            "❓ Contact the administrator for support."
        )

    elif call.data == "logout":

        user_states.pop(call.from_user.id, None)

        bot.send_message(
            call.message.chat.id,
            "🚪 You have been logged out.",
            reply_markup=login_keyboard()
        )


# =========================
# Run Bot
# =========================

print("🚀 Trading Bot is running...")

bot.infinity_polling()

