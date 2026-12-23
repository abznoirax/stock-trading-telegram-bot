from app.keyboards.main_keyboard import main_menu


def register_start_handlers(bot):

    @bot.message_handler(commands=["start"])
    def start_command(message):
        bot.send_message(
            message.chat.id,
            (
                "Welcome to Stock Trading Bot! 👋\n\n"
                "You can manage your trading database here.\n\n"
                "Please select an option:"
            ),
            reply_markup=main_menu()
        )

    @bot.message_handler(commands=["help"])
    @bot.message_handler(func=lambda message: message.text == "ℹ️ Help")
    def help_command(message):
        bot.send_message(
            message.chat.id,
            (
                "Stock Trading Bot Help\n\n"
                "👤 Investors - Manage investors\n"
                "📈 Stocks - Manage stocks\n"
                "📋 Orders - Manage orders\n"
                "💰 Trades - Manage trades"
            ),
            reply_markup=main_menu()
        )

    @bot.message_handler(func=lambda message: message.text == "🔙 Main Menu")
    def back_to_main(message):
        bot.send_message(
            message.chat.id,
            "Main Menu",
            reply_markup=main_menu()
        )