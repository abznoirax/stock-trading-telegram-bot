from telebot.types import ReplyKeyboardMarkup, KeyboardButton


def investor_menu():
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)

    keyboard.add(
        KeyboardButton("➕ Add Investor"),
        KeyboardButton("📋 List Investors"),
        KeyboardButton("🔍 Find Investor"),
        KeyboardButton("✏️ Update Investor"),
        KeyboardButton("🗑 Delete Investor"),
        KeyboardButton("🔙 Main Menu"),
    )

    return keyboard