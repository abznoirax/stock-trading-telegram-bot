from telebot.types import ReplyKeyboardMarkup, KeyboardButton


def main_menu():
    keyboard = ReplyKeyboardMarkup(
        resize_keyboard=True,
        row_width=2
    )

    keyboard.add(
        KeyboardButton("👤 Investors"),
        KeyboardButton("📈 Stocks"),
        KeyboardButton("📋 Orders"),
        KeyboardButton("💰 Trades"),
    )

    keyboard.add(
        KeyboardButton("ℹ️ Help")
    )

    return keyboard