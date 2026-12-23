from telebot.types import ReplyKeyboardMarkup, KeyboardButton


def order_menu():
    keyboard = ReplyKeyboardMarkup(
        resize_keyboard=True,
        row_width=2
    )

    keyboard.add(
        KeyboardButton("➕ Add Order"),
        KeyboardButton("📋 List Orders"),
        KeyboardButton("🔍 Find Order"),
        KeyboardButton("👤 Investor Orders"),
        KeyboardButton("📈 Stock Orders"),
        KeyboardButton("✏️ Update Order"),
        KeyboardButton("🗑 Delete Order"),
        KeyboardButton("🔙 Main Menu"),
    )

    return keyboard