from telebot.types import ReplyKeyboardMarkup, KeyboardButton


def trade_menu():
    keyboard = ReplyKeyboardMarkup(
        resize_keyboard=True,
        row_width=2
    )

    keyboard.add(
        KeyboardButton("➕ Add Trade"),
        KeyboardButton("📋 List Trades"),
        KeyboardButton("🔍 Find Trade"),
        KeyboardButton("📑 Trades by Order"),
    )

    keyboard.add(KeyboardButton("🏠 Main Menu"))

    return keyboard