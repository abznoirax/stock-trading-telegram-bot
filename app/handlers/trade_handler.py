import logging
from decimal import Decimal, InvalidOperation

from app.database.session import SessionLocal
from app.services import trade_service
from app.keyboards.trade_keyboard import trade_menu
from app.keyboards.main_keyboard import main_menu


logger = logging.getLogger(__name__)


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

    def reply(message, text):
        bot.send_message(message.chat.id, text, reply_markup=trade_menu())

    def is_cancel(message):
        return (message.text or "").strip().lower() in {"/cancel", "cancel"}

    def cancel(message):
        reply(message, "Operation cancelled.")

    def parse_positive_int(message):
        value = int((message.text or "").strip())

        if value <= 0:
            raise ValueError

        return value

    def ask(message, text, next_step, *args):
        msg = bot.send_message(message.chat.id, text)
        bot.register_next_step_handler(msg, next_step, *args)

    def send_trades(message, trades, empty_text, end_text):
        if not trades:
            reply(message, empty_text)
            return

        for trade in trades:
            bot.send_message(message.chat.id, format_trade(trade))

        reply(message, end_text)

    # -------------------------
    # Trade menu
    # -------------------------

    @bot.message_handler(func=lambda message: message.text == "💰 Trades")
    def show_trade_menu(message):
        reply(message, "💰 Trade Management\nChoose an operation:")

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
        ask(message, "Enter traded quantity (or /cancel):", get_quantity)

    def get_quantity(message):
        if is_cancel(message):
            return cancel(message)

        try:
            quantity = parse_positive_int(message)
        except ValueError:
            ask(message, "Invalid quantity. Enter a positive integer:",
                get_quantity)
            return

        ask(message, "Enter execution price per share:",
            get_execution_price, quantity)

    def get_execution_price(message, quantity):
        if is_cancel(message):
            return cancel(message)

        try:
            price = Decimal((message.text or "").strip())

            if not price.is_finite() or price <= 0:
                raise ValueError

        except (InvalidOperation, ValueError):
            ask(message, "Invalid price. Enter a positive number:",
                get_execution_price, quantity)
            return

        ask(message, "Enter Buy Order Number:",
            get_buy_order, quantity, price)

    def get_buy_order(message, quantity, price):
        if is_cancel(message):
            return cancel(message)

        try:
            buy_order_number = parse_positive_int(message)
        except ValueError:
            ask(message, "Invalid order number. Enter a positive integer:",
                get_buy_order, quantity, price)
            return

        ask(message, "Enter Sell Order Number:",
            save_trade, quantity, price, buy_order_number)

    def save_trade(message, quantity, price, buy_order_number):
        if is_cancel(message):
            return cancel(message)

        try:
            sell_order_number = parse_positive_int(message)
        except ValueError:
            ask(message, "Invalid order number. Enter a positive integer:",
                save_trade, quantity, price, buy_order_number)
            return

        trade_data = {
            "tradedQuantity": quantity,
            "executionPricePerShare": price,
            "buyOrderNumber": buy_order_number,
            "sellOrderNumber": sell_order_number,
        }

        try:
            with SessionLocal() as db:
                trade = trade_service.register_trade(db, trade_data)

            reply(
                message,
                "✅ Trade created successfully!\n\n" + format_trade(trade)
            )

        except ValueError as error:
            reply(message, f"❌ Could not create trade:\n{error}")
        except Exception:
            logger.exception("Trade creation failed")
            reply(message, "❌ Could not create trade. Please try again.")

    # -------------------------
    # List Trades
    # -------------------------

    @bot.message_handler(func=lambda message: message.text == "📋 List Trades")
    def list_trades_handler(message):
        try:
            with SessionLocal() as db:
                trades = trade_service.list_trades(db)

            send_trades(
                message, trades,
                "No trades found.", "End of trade list."
            )

        except Exception:
            logger.exception("Listing trades failed")
            reply(message, "❌ Could not load trades. Please try again.")

    # -------------------------
    # Find Trade
    # -------------------------

    @bot.message_handler(func=lambda message: message.text == "🔍 Find Trade")
    def find_trade_start(message):
        ask(message, "Enter Trade ID:", find_trade_handler)

    def find_trade_handler(message):
        if is_cancel(message):
            return cancel(message)

        try:
            trade_id = parse_positive_int(message)
        except ValueError:
            reply(message, "Invalid Trade ID.")
            return

        try:
            with SessionLocal() as db:
                trade = trade_service.find_trade(db, trade_id)

            if trade is None:
                reply(message, "Trade not found.")
                return

            reply(message, format_trade(trade))

        except Exception:
            logger.exception("Finding trade failed")
            reply(message, "❌ Could not load the trade. Please try again.")

    # -------------------------
    # Trades by Order
    # -------------------------

    @bot.message_handler(
        func=lambda message: message.text == "📑 Trades by Order"
    )
    def order_trades_start(message):
        ask(message, "Enter Order Number:", order_trades_handler)

    def order_trades_handler(message):
        if is_cancel(message):
            return cancel(message)

        try:
            order_number = parse_positive_int(message)
        except ValueError:
            reply(message, "Invalid Order Number.")
            return

        try:
            with SessionLocal() as db:
                trades = trade_service.list_order_trades(db, order_number)

            send_trades(
                message, trades,
                "No trades found for this order.", "End of order trades."
            )

        except Exception:
            logger.exception("Listing order trades failed")
            reply(message, "❌ Could not load trades. Please try again.")