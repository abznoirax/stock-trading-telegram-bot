from decimal import Decimal, InvalidOperation

from sqlalchemy.exc import IntegrityError

from app.database.session import SessionLocal
from app.services import stock_service
from app.keyboards.stock_keyboard import stock_menu
from app.keyboards.main_keyboard import main_menu

import logging

logger = logging.getLogger(__name__)


def register_stock_handlers(bot):

    def get_db():
        return SessionLocal()

    def cancel_check(message):
        return message.text.strip().lower() in ["/cancel", "cancel"]

    def cancel(message):
        bot.send_message(
            message.chat.id,
            "Operation cancelled.",
            reply_markup=stock_menu()
        )

    def show_stock(stock):
        return (
            f"Stock ID: {stock.stockID}\n"
            f"Company: {stock.companyName}\n"
            f"Ticker: {stock.ticker}\n"
            f"Market: {stock.marketName}\n"
            f"Industry: {stock.industryGroup or '-'}\n"
            f"Last Price: {stock.lastTradePrice}\n"
            f"Trading Status: {stock.tradingStatus}"
        )

    # Open stock menu
    @bot.message_handler(func=lambda m: m.text == "📈 Stocks")
    def open_stock_menu(message):
        bot.send_message(
            message.chat.id,
            "Stock Management",
            reply_markup=stock_menu()
        )

    # List stocks
    @bot.message_handler(func=lambda m: m.text == "📋 List Stocks")
    def list_stocks(message):
        db = get_db()

        try:
            stocks = stock_service.list_stocks(db)

            if not stocks:
                bot.send_message(message.chat.id, "No stocks found.")
                return

            for stock in stocks:
                bot.send_message(
                    message.chat.id,
                    show_stock(stock)
                )

        finally:
            db.close()

    # Find stock
    @bot.message_handler(func=lambda m: m.text == "🔍 Find Stock")
    def find_stock_start(message):
        msg = bot.send_message(
            message.chat.id,
            "Enter Stock ID:"
        )
        bot.register_next_step_handler(msg, find_stock_process)

    def find_stock_process(message):
        if cancel_check(message):
            return cancel(message)

        try:
            stock_id = int(message.text.strip())

            db = get_db()
            try:
                stock = stock_service.find_stock(db, stock_id)
            finally:
                db.close()

            if stock:
                bot.send_message(
                    message.chat.id,
                    show_stock(stock),
                    reply_markup=stock_menu()
                )
            else:
                bot.send_message(
                    message.chat.id,
                    "Stock not found.",
                    reply_markup=stock_menu()
                )

        except ValueError:
            bot.send_message(
                message.chat.id,
                "Please enter a valid numeric ID.",
                reply_markup=stock_menu()
            )

    # Add stock
    @bot.message_handler(func=lambda m: m.text == "➕ Add Stock")
    def add_stock_start(message):
        msg = bot.send_message(message.chat.id, "Enter company name:")
        bot.register_next_step_handler(msg, get_company_name)

    def get_company_name(message):
        if cancel_check(message):
            return cancel(message)

        data = {"companyName": message.text.strip()}

        msg = bot.send_message(message.chat.id, "Enter ticker:")
        bot.register_next_step_handler(msg, get_ticker, data)

    def get_ticker(message, data):
        if cancel_check(message):
            return cancel(message)

        data["ticker"] = message.text.strip().upper()

        msg = bot.send_message(message.chat.id, "Enter market name:")
        bot.register_next_step_handler(msg, get_market_name, data)

    def get_market_name(message, data):
        if cancel_check(message):
            return cancel(message)

        data["marketName"] = message.text.strip()

        msg = bot.send_message(message.chat.id, "Enter industry group:")
        bot.register_next_step_handler(msg, get_industry, data)

    def get_industry(message, data):
        if cancel_check(message):
            return cancel(message)

        data["industryGroup"] = message.text.strip()

        msg = bot.send_message(message.chat.id, "Enter last trade price:")
        bot.register_next_step_handler(msg, get_price, data)

    def get_price(message, data):
        if cancel_check(message):
            return cancel(message)

        try:
            price = Decimal(message.text.strip())

            if not price.is_finite() or price < 0:
                raise ValueError

            data["lastTradePrice"] = float(price)

        except (InvalidOperation, ValueError):
            msg = bot.send_message(
                message.chat.id,
                "Invalid price. Enter a non-negative number:"
            )
            bot.register_next_step_handler(msg, get_price, data)
            return

        msg = bot.send_message(
            message.chat.id,
            "Enter trading status (Active / Suspended / Inactive):"
        )
        bot.register_next_step_handler(msg, get_status, data)

    def get_status(message, data):
        if cancel_check(message):
            return cancel(message)

        status = message.text.strip().capitalize()

        if status not in {"Active", "Suspended", "Inactive"}:
            msg = bot.send_message(
                message.chat.id,
                "Invalid status. Enter Active, Suspended or Inactive:"
            )
            bot.register_next_step_handler(msg, get_status, data)
            return

        data["tradingStatus"] = status

        db = get_db()

        try:
            stock = stock_service.register_stock(db, data)

            bot.send_message(
                message.chat.id,
                f"Stock created successfully!\n\n{show_stock(stock)}",
                reply_markup=stock_menu()
            )

        except ValueError as error:
            bot.send_message(
                message.chat.id,
                f"Could not create stock.\n{error}",
                reply_markup=stock_menu()
            )
        except IntegrityError:
            bot.send_message(
                message.chat.id,
                "Could not create stock. This ticker already exists or the data is invalid.",
                reply_markup=stock_menu()
            )
        except Exception:
            logger.exception("Stock creation failed")
            bot.send_message(
                message.chat.id,
                "Could not create stock. Please try again.",
                reply_markup=stock_menu()
            )

        finally:
            db.close()

    # Update stock
    @bot.message_handler(func=lambda m: m.text == "✏️ Update Stock")
    def update_stock_start(message):
        msg = bot.send_message(
            message.chat.id,
            "Enter Stock ID to update:"
        )
        bot.register_next_step_handler(msg, update_stock_process)

    def update_stock_process(message):
        if cancel_check(message):
            return cancel(message)

        try:
            stock_id = int(message.text.strip())
        except ValueError:
            bot.send_message(
                message.chat.id,
                "Invalid Stock ID.",
                reply_markup=stock_menu()
            )
            return

        db = get_db()

        try:
            stock = stock_service.find_stock(db, stock_id)
        finally:
            db.close()

        if not stock:
            bot.send_message(
                message.chat.id,
                "Stock not found.",
                reply_markup=stock_menu()
            )
            return

        data = {}

        msg = bot.send_message(
            message.chat.id,
            "Enter new company name (or - to keep current):"
        )
        bot.register_next_step_handler(
            msg, update_company, stock_id, data
        )

    def update_company(message, stock_id, data):
        if cancel_check(message):
            return cancel(message)

        if message.text.strip() != "-":
            data["companyName"] = message.text.strip()

        msg = bot.send_message(
            message.chat.id,
            "Enter new ticker (or - to keep current):"
        )
        bot.register_next_step_handler(
            msg, update_ticker, stock_id, data
        )

    def update_ticker(message, stock_id, data):
        if cancel_check(message):
            return cancel(message)

        if message.text.strip() != "-":
            data["ticker"] = message.text.strip().upper()

        msg = bot.send_message(
            message.chat.id,
            "Enter new market name (or - to keep current):"
        )
        bot.register_next_step_handler(
            msg, update_market, stock_id, data
        )

    def update_market(message, stock_id, data):
        if cancel_check(message):
            return cancel(message)

        if message.text.strip() != "-":
            data["marketName"] = message.text.strip()

        msg = bot.send_message(
            message.chat.id,
            "Enter new industry group (or - to keep current):"
        )
        bot.register_next_step_handler(
            msg, update_industry, stock_id, data
        )

    def update_industry(message, stock_id, data):
        if cancel_check(message):
            return cancel(message)

        if message.text.strip() != "-":
            data["industryGroup"] = message.text.strip()

        msg = bot.send_message(
            message.chat.id,
            "Enter new price (or - to keep current):"
        )
        bot.register_next_step_handler(
            msg, update_price, stock_id, data
        )

    def update_price(message, stock_id, data):
        if cancel_check(message):
            return cancel(message)

        value = message.text.strip()

        if value != "-":
            try:
                price = Decimal(value)

                if not price.is_finite() or price < 0:
                    raise ValueError

                data["lastTradePrice"] = float(price)

            except (InvalidOperation, ValueError):
                msg = bot.send_message(
                    message.chat.id,
                    "Invalid price. Enter a non-negative number or -:"
                )
                bot.register_next_step_handler(
                    msg, update_price, stock_id, data
                )
                return

        msg = bot.send_message(
            message.chat.id,
            "Enter new status (Active / Suspended / Inactive) or -:"
        )
        bot.register_next_step_handler(
            msg, update_status, stock_id, data
        )

    def update_status(message, stock_id, data):
        if cancel_check(message):
            return cancel(message)

        value = message.text.strip()

        if value != "-":
            status = value.capitalize()

            if status not in {"Active", "Suspended", "Inactive"}:
                msg = bot.send_message(
                    message.chat.id,
                    "Invalid status. Enter Active, Suspended, Inactive or -:"
                )
                bot.register_next_step_handler(
                    msg, update_status, stock_id, data
                )
                return

            data["tradingStatus"] = status

        if not data:
            bot.send_message(
                message.chat.id,
                "No changes were made.",
                reply_markup=stock_menu()
            )
            return

        db = get_db()

        try:
            stock = stock_service.modify_stock(db, stock_id, data)

            if stock:
                bot.send_message(
                    message.chat.id,
                    f"Stock updated successfully!\n\n{show_stock(stock)}",
                    reply_markup=stock_menu()
                )
            else:
                bot.send_message(
                    message.chat.id,
                    "Stock not found.",
                    reply_markup=stock_menu()
                )

        except ValueError as error:
            bot.send_message(
                message.chat.id,
                f"Could not update stock.\n{error}",
                reply_markup=stock_menu()
            )
        except IntegrityError:
            bot.send_message(
                message.chat.id,
                "Could not update stock. This ticker already exists or the data is invalid.",
                reply_markup=stock_menu()
            )
        except Exception:
            logger.exception("Stock creation failed")
            bot.send_message(
                message.chat.id,
                "Could not update stock. Please try again.",
                reply_markup=stock_menu()
            )

        finally:
            db.close()

    # Delete stock
    @bot.message_handler(func=lambda m: m.text == "🗑 Delete Stock")
    def delete_stock_start(message):
        msg = bot.send_message(
            message.chat.id,
            "Enter Stock ID to delete:"
        )
        bot.register_next_step_handler(
            msg, delete_stock_process
        )

    def delete_stock_process(message):
        if cancel_check(message):
            return cancel(message)

        try:
            stock_id = int(message.text.strip())
        except ValueError:
            bot.send_message(
                message.chat.id,
                "Invalid Stock ID.",
                reply_markup=stock_menu()
            )
            return

        db = get_db()

        try:
            deleted = stock_service.remove_stock(db, stock_id)

            bot.send_message(
                message.chat.id,
                "Stock deleted successfully."
                if deleted else "Stock not found.",
                reply_markup=stock_menu()
            )

        except Exception:
            bot.send_message(
                message.chat.id,
                "Could not delete stock. It may have related orders.",
                reply_markup=stock_menu()
            )

        finally:
            db.close()

    # Back to main menu
    @bot.message_handler(func=lambda m: m.text == "🔙 Main Menu")
    def back_to_main(message):
        bot.send_message(
            message.chat.id,
            "Main Menu",
            reply_markup=main_menu()
        )