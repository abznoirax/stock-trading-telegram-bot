from app.services.auth_service import is_authorized


def register_auth_handlers(bot):

    @bot.message_handler(
        func=lambda message: message.chat.type != "private"
        or not is_authorized(message.from_user.id)
    )
    def unauthorized_user(message):
        bot.reply_to(
            message,
            "⛔ You are not authorized to use this bot."
        )