import telebot

from app.config.settings import BOT_TOKEN
from app.handlers.start_handler import register_start_handlers
from app.handlers.investor_handler import register_investor_handlers
from app.handlers.stock_handler import register_stock_handlers
from app.handlers.order_handler import register_order_handlers
from app.handlers.trade_handler import register_trade_handlers
from app.handlers.auth_handler import register_auth_handlers


bot = telebot.TeleBot(BOT_TOKEN)

register_auth_handlers(bot)
register_start_handlers(bot)
register_investor_handlers(bot)
register_stock_handlers(bot)
register_order_handlers(bot)
register_trade_handlers(bot)

@bot.message_handler(func=lambda message: True)
def unknown_message(message):
    bot.send_message(
        message.chat.id,
        "Please select an option from the menu."
    )


if __name__ == "__main__":
    print("Telegram Bot is running...")

    bot.infinity_polling(
        skip_pending=True,
        timeout=30
    )