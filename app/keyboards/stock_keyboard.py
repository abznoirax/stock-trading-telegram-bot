from telebot.types import ReplyKeyboardMarkup, KeyboardButton


def stock_menu():
    keyboard = ReplyKeyboardMarkup(
        resize_keyboard=True,
        row_width=2
    )

    keyboard.add(
        KeyboardButton("➕ Add Stock"),
        KeyboardButton("📋 List Stocks"),
        KeyboardButton("🔍 Find Stock"),
        KeyboardButton("✏️ Update Stock"),
        KeyboardButton("🗑 Delete Stock"),
        KeyboardButton("🔙 Main Menu"),
    )

    return keyboard