
from decimal import Decimal, InvalidOperation

from app.database.session import SessionLocal
from app.services import trade_service
from app.keyboards.trade_keyboard import trade_menu
from app.keyboards.main_keyboard import main_menu


def register_trade_handlers(bot):

    # -------------------------
    # Helper functions
    # -------------------------

    def format_trade(trade):
        return (
            f"Trade ID: {trade.tradeID}\n"
            f"Quantity: {trade.tradedQuantity}\n"
            f"Execution Price: {trade.executionPricePerShare}\n"
            f"Total Amount: {trade.totalAmount}\n"
            f"Date: {trade.tradeDateTime}\n"
            f"Buy Order: {trade.buyOrderNumber}\n"
            f"Sell Order: {trade.sellOrderNumber}"
        )

    def get_trade(db, trade_id):
        return trade_service.find_trade(db, trade_id)

    # -------------------------
    # Trade menu
    # -------------------------

    @bot.message_handler(func=lambda message: message.text == "💰 Trades")
    def show_trade_menu(message):
        bot.send_message(
            message.chat.id,
            "💰 Trade Management\nChoose an operation:",
            reply_markup=trade_menu()
        )

    @bot.message_handler(func=lambda message: message.text == "🏠 Main Menu")
    def return_main_menu(message):
        bot.send_message(
            message.chat.id,
            "Main Menu:",
            reply_markup=main_menu()
        )

    # -------------------------
    # Add Trade
    # -------------------------

    @bot.message_handler(func=lambda message: message.text == "➕ Add Trade")
    def add_trade_start(message):
        msg = bot.send_message(
            message.chat.id,
            "Enter traded quantity:"
        )
        bot.register_next_step_handler(msg, get_quantity)

    def get_quantity(message):
        try:
            quantity = int(message.text.strip())

            if quantity <= 0:
                raise ValueError

            msg = bot.send_message(
                message.chat.id,
                "Enter execution price per share:"
            )
            bot.register_next_step_handler(
                msg, get_execution_price, quantity
            )

        except (ValueError, AttributeError):
            msg = bot.send_message(
                message.chat.id,
                "Invalid quantity. Enter a positive integer:"
            )
            bot.register_next_step_handler(msg, get_quantity)

    def get_execution_price(message, quantity):
        try:
            price = Decimal(message.text.strip())

            if price <= 0:
                raise ValueError

            msg = bot.send_message(
                message.chat.id,
                "Enter Buy Order Number:"
            )
            bot.register_next_step_handler(
                msg, get_buy_order, quantity, price
            )

        except (InvalidOperation, ValueError, AttributeError):
            msg = bot.send_message(
                message.chat.id,
                "Invalid price. Enter a positive number:"
            )
            bot.register_next_step_handler(
                msg, get_execution_price, quantity
            )

    def get_buy_order(message, quantity, price):
        try:
            buy_order_number = int(message.text.strip())

            if buy_order_number <= 0:
                raise ValueError

            msg = bot.send_message(
                message.chat.id,
                "Enter Sell Order Number:"
            )
            bot.register_next_step_handler(
                msg,
                save_trade,
                quantity,
                price,
                buy_order_number
            )

        except (ValueError, AttributeError):
            msg = bot.send_message(
                message.chat.id,
                "Invalid order number. Enter a positive integer:"
            )
            bot.register_next_step_handler(
                msg, get_buy_order, quantity, price
            )

    def save_trade(message, quantity, price, buy_order_number):
        try:
            sell_order_number = int(message.text.strip())

            if sell_order_number <= 0:
                raise ValueError

            trade_data = {
                "tradedQuantity": quantity,
                "executionPricePerShare": price,
                "buyOrderNumber": buy_order_number,
                "sellOrderNumber": sell_order_number,
            }

            with SessionLocal() as db:
                trade = trade_service.register_trade(db, trade_data)

            bot.send_message(
                message.chat.id,
                "✅ Trade created successfully!\n\n"
                + format_trade(trade),
                reply_markup=trade_menu()
            )

        except (ValueError, AttributeError) as error:
            bot.send_message(
                message.chat.id,
                f"❌ Could not create trade:\n{error}",
                reply_markup=trade_menu()
            )
        except Exception as error:
            bot.send_message(
                message.chat.id,
                f"❌ Error creating trade:\n{error}",
                reply_markup=trade_menu()
            )

    # -------------------------
    # List Trades
    # -------------------------

    @bot.message_handler(func=lambda message: message.text == "📋 List Trades")
    def list_trades_handler(message):
        try:
            with SessionLocal() as db:
                trades = trade_service.list_trades(db)

            if not trades:
                bot.send_message(
                    message.chat.id,
                    "No trades found.",
                    reply_markup=trade_menu()
                )
                return

            for trade in trades:
                bot.send_message(
                    message.chat.id,
                    format_trade(trade)
                )

            bot.send_message(
                message.chat.id,
                "End of trade list.",
                reply_markup=trade_menu()
            )

        except Exception as error:
            bot.send_message(
                message.chat.id,
                f"❌ Error: {error}",
                reply_markup=trade_menu()
            )

    # -------------------------
    # Find Trade
    # -------------------------

    @bot.message_handler(func=lambda message: message.text == "🔍 Find Trade")
    def find_trade_start(message):
        msg = bot.send_message(
            message.chat.id,
            "Enter Trade ID:"
        )
        bot.register_next_step_handler(msg, find_trade_handler)

    def find_trade_handler(message):
        try:
            trade_id = int(message.text.strip())

            with SessionLocal() as db:
                trade = get_trade(db, trade_id)

            if trade is None:
                bot.send_message(
                    message.chat.id,
                    "Trade not found.",
                    reply_markup=trade_menu()
                )
                return

            bot.send_message(
                message.chat.id,
                format_trade(trade),
                reply_markup=trade_menu()
            )

        except (ValueError, AttributeError):
            bot.send_message(
                message.chat.id,
                "Invalid Trade ID.",
                reply_markup=trade_menu()
            )
        except Exception as error:
            bot.send_message(
                message.chat.id,
                f"❌ Error: {error}",
                reply_markup=trade_menu()
            )

    # -------------------------
    # Trades by Order
    # -------------------------

    @bot.message_handler(
        func=lambda message: message.text == "📑 Trades by Order"
    )
    def order_trades_start(message):
        msg = bot.send_message(
            message.chat.id,
            "Enter Order Number:"
        )
        bot.register_next_step_handler(
            msg, order_trades_handler
        )

    def order_trades_handler(message):
        try:
            order_number = int(message.text.strip())

            with SessionLocal() as db:
                trades = trade_service.list_order_trades(
                    db, order_number
                )

            if not trades:
                bot.send_message(
                    message.chat.id,
                    "No trades found for this order.",
                    reply_markup=trade_menu()
                )
                return

            for trade in trades:
                bot.send_message(
                    message.chat.id,
                    format_trade(trade)
                )

            bot.send_message(
                message.chat.id,
                "End of order trades.",
                reply_markup=trade_menu()
            )

        except (ValueError, AttributeError):
            bot.send_message(
                message.chat.id,
                "Invalid Order Number.",
                reply_markup=trade_menu()
            )
        except Exception as error:
            bot.send_message(
                message.chat.id,
                f"❌ Error: {error}",
                reply_markup=trade_menu()
            )
