import logging
from decimal import Decimal, InvalidOperation

from app.database.session import SessionLocal
from app.services import order_service
from app.keyboards.order_keyboard import order_menu
from app.keyboards.main_keyboard import main_menu


logger = logging.getLogger(__name__)


def register_order_handlers(bot):

    def get_db():
        return SessionLocal()

    def cancel_check(message):
        return message.text.strip().lower() in ["/cancel", "cancel"]

    def cancel(message):
        bot.send_message(
            message.chat.id,
            "Operation cancelled.",
            reply_markup=order_menu()
        )

    def show_order(order):
        return (
            f"Order Number: {order.orderNumber}\n"
            f"Type: {order.orderType}\n"
            f"Quantity: {order.requestedQuantity}\n"
            f"Price per Share: {order.offeredPricePerShare}\n"
            f"Status: {order.orderStatus}\n"
            f"Investor ID: {order.investorID}\n"
            f"Stock ID: {order.stockID}\n"
            f"Date: {order.orderDateTime}"
        )

    def send_orders(message, orders):
        if not orders:
            bot.send_message(message.chat.id, "No orders found.")
            return

        for order in orders:
            bot.send_message(
                message.chat.id,
                show_order(order)
            )

    # Open order menu
    @bot.message_handler(func=lambda m: m.text == "📋 Orders")
    def open_order_menu(message):
        bot.send_message(
            message.chat.id,
            "Order Management",
            reply_markup=order_menu()
        )

    # List all orders
    @bot.message_handler(func=lambda m: m.text == "📋 List Orders")
    def list_orders(message):
        db = get_db()
        try:
            orders = order_service.list_orders(db)
            send_orders(message, orders)
        finally:
            db.close()

    # Find order
    @bot.message_handler(func=lambda m: m.text == "🔍 Find Order")
    def find_order_start(message):
        msg = bot.send_message(message.chat.id, "Enter Order Number:")
        bot.register_next_step_handler(msg, find_order_process)

    def find_order_process(message):
        if cancel_check(message):
            return cancel(message)

        try:
            order_number = int(message.text.strip())
        except ValueError:
            bot.send_message(
                message.chat.id,
                "Invalid order number.",
                reply_markup=order_menu()
            )
            return

        db = get_db()
        try:
            order = order_service.find_order(db, order_number)

            if order:
                bot.send_message(
                    message.chat.id,
                    show_order(order),
                    reply_markup=order_menu()
                )
            else:
                bot.send_message(
                    message.chat.id,
                    "Order not found.",
                    reply_markup=order_menu()
                )
        finally:
            db.close()

    # List orders by investor
    @bot.message_handler(func=lambda m: m.text == "👤 Investor Orders")
    def investor_orders_start(message):
        msg = bot.send_message(message.chat.id, "Enter Investor ID:")
        bot.register_next_step_handler(msg, investor_orders_process)

    def investor_orders_process(message):
        if cancel_check(message):
            return cancel(message)

        try:
            investor_id = int(message.text.strip())
        except ValueError:
            bot.send_message(
                message.chat.id,
                "Invalid Investor ID.",
                reply_markup=order_menu()
            )
            return

        db = get_db()
        try:
            orders = order_service.list_investor_orders(db, investor_id)
            send_orders(message, orders)
        finally:
            db.close()

        bot.send_message(
            message.chat.id,
            "Order menu:",
            reply_markup=order_menu()
        )

    # List orders by stock
    @bot.message_handler(func=lambda m: m.text == "📈 Stock Orders")
    def stock_orders_start(message):
        msg = bot.send_message(message.chat.id, "Enter Stock ID:")
        bot.register_next_step_handler(msg, stock_orders_process)

    def stock_orders_process(message):
        if cancel_check(message):
            return cancel(message)

        try:
            stock_id = int(message.text.strip())
        except ValueError:
            bot.send_message(
                message.chat.id,
                "Invalid Stock ID.",
                reply_markup=order_menu()
            )
            return

        db = get_db()
        try:
            orders = order_service.list_stock_orders(db, stock_id)
            send_orders(message, orders)
        finally:
            db.close()

        bot.send_message(
            message.chat.id,
            "Order menu:",
            reply_markup=order_menu()
        )

    # Add order
    @bot.message_handler(func=lambda m: m.text == "➕ Add Order")
    def add_order_start(message):
        msg = bot.send_message(
            message.chat.id,
            "Enter order type (Buy / Sell):"
        )
        bot.register_next_step_handler(msg, get_order_type)

    def get_order_type(message):
        if cancel_check(message):
            return cancel(message)

        order_type = message.text.strip().capitalize()

        if order_type not in {"Buy", "Sell"}:
            msg = bot.send_message(
                message.chat.id,
                "Enter Buy or Sell:"
            )
            bot.register_next_step_handler(msg, get_order_type)
            return

        data = {"orderType": order_type}

        msg = bot.send_message(message.chat.id, "Enter requested quantity:")
        bot.register_next_step_handler(msg, get_quantity, data)

    def get_quantity(message, data):
        if cancel_check(message):
            return cancel(message)

        try:
            quantity = int(message.text.strip())
            if quantity <= 0:
                raise ValueError
        except ValueError:
            msg = bot.send_message(
                message.chat.id,
                "Enter a positive integer quantity:"
            )
            bot.register_next_step_handler(msg, get_quantity, data)
            return

        data["requestedQuantity"] = quantity

        msg = bot.send_message(
            message.chat.id,
            "Enter offered price per share:"
        )
        bot.register_next_step_handler(msg, get_price, data)

    def get_price(message, data):
        if cancel_check(message):
            return cancel(message)

        try:
            price = Decimal(message.text.strip())

            if not price.is_finite() or price <= 0:
                raise ValueError

        except (InvalidOperation, ValueError):
            msg = bot.send_message(
                message.chat.id,
                "Enter a valid positive price:"
            )
            bot.register_next_step_handler(msg, get_price, data)
            return

        data["offeredPricePerShare"] = price

        msg = bot.send_message(message.chat.id, "Enter Investor ID:")
        bot.register_next_step_handler(msg, get_investor_id, data)

    def get_investor_id(message, data):
        if cancel_check(message):
            return cancel(message)

        try:
            investor_id = int(message.text.strip())
            if investor_id <= 0:
                raise ValueError
        except ValueError:
            msg = bot.send_message(
                message.chat.id,
                "Enter a valid Investor ID:"
            )
            bot.register_next_step_handler(msg, get_investor_id, data)
            return

        data["investorID"] = investor_id

        msg = bot.send_message(message.chat.id, "Enter Stock ID:")
        bot.register_next_step_handler(msg, get_stock_id, data)

    def get_stock_id(message, data):
        if cancel_check(message):
            return cancel(message)

        try:
            stock_id = int(message.text.strip())
            if stock_id <= 0:
                raise ValueError
        except ValueError:
            msg = bot.send_message(
                message.chat.id,
                "Enter a valid Stock ID:"
            )
            bot.register_next_step_handler(msg, get_stock_id, data)
            return

        data["stockID"] = stock_id

        db = get_db()
        try:
            order = order_service.register_order(db, data)

            # Reload to show the final status after automatic matching.
            db.refresh(order)

            bot.send_message(
                message.chat.id,
                f"Order created successfully!\n\n{show_order(order)}",
                reply_markup=order_menu()
            )

        except ValueError as error:
            bot.send_message(
                message.chat.id,
                f"Could not create order.\n{error}",
                reply_markup=order_menu()
            )
        except Exception:
            logger.exception("Order creation failed")
            bot.send_message(
                message.chat.id,
                "Order processing failed. Please try again.",
                reply_markup=order_menu()
            )
        finally:
            db.close()

    # Update order
    @bot.message_handler(func=lambda m: m.text == "✏️ Update Order")
    def update_order_start(message):
        msg = bot.send_message(
            message.chat.id,
            "Enter Order Number to update:"
        )
        bot.register_next_step_handler(msg, update_order_process)

    def update_order_process(message):
        if cancel_check(message):
            return cancel(message)

        try:
            order_number = int(message.text.strip())
        except ValueError:
            bot.send_message(
                message.chat.id,
                "Invalid Order Number.",
                reply_markup=order_menu()
            )
            return

        db = get_db()
        try:
            order = order_service.find_order(db, order_number)

            if not order:
                bot.send_message(
                    message.chat.id,
                    "Order not found.",
                    reply_markup=order_menu()
                )
                return

            if order.orderStatus != "Pending":
                bot.send_message(
                    message.chat.id,
                    "Only Pending orders can be updated.",
                    reply_markup=order_menu()
                )
                return

        finally:
            db.close()

        data = {}

        msg = bot.send_message(
            message.chat.id,
            "Enter new quantity (or - to keep current):"
        )
        bot.register_next_step_handler(
            msg, update_quantity, order_number, data
        )

    def update_quantity(message, order_number, data):
        if cancel_check(message):
            return cancel(message)

        value = message.text.strip()

        if value != "-":
            try:
                quantity = int(value)
                if quantity <= 0:
                    raise ValueError
                data["requestedQuantity"] = quantity
            except ValueError:
                msg = bot.send_message(
                    message.chat.id,
                    "Enter a positive integer or -:"
                )
                bot.register_next_step_handler(
                    msg, update_quantity, order_number, data
                )
                return

        msg = bot.send_message(
            message.chat.id,
            "Enter new price (or - to keep current):"
        )
        bot.register_next_step_handler(
            msg, update_price, order_number, data
        )

    def update_price(message, order_number, data):
        if cancel_check(message):
            return cancel(message)

        value = message.text.strip()

        if value != "-":
            try:
                price = Decimal(value)

                if not price.is_finite() or price <= 0:
                    raise ValueError

                data["offeredPricePerShare"] = price

            except (InvalidOperation, ValueError):
                msg = bot.send_message(
                    message.chat.id,
                    "Enter a valid positive price or -:"
                )
                bot.register_next_step_handler(
                    msg, update_price, order_number, data
                )
                return

        if not data:
            bot.send_message(
                message.chat.id,
                "No changes were made.",
                reply_markup=order_menu()
            )
            return

        db = get_db()
        try:
            order = order_service.modify_order(
                db, order_number, data
            )

            if order is None:
                bot.send_message(
                    message.chat.id,
                    "Order not found.",
                    reply_markup=order_menu()
                )
                return

            bot.send_message(
                message.chat.id,
                f"Order updated!\n\n{show_order(order)}",
                reply_markup=order_menu()
            )

        except ValueError as error:
            bot.send_message(
                message.chat.id,
                f"Update failed.\n{error}",
                reply_markup=order_menu()
            )
        except Exception:
            logger.exception("Order update failed")
            bot.send_message(
                message.chat.id,
                "Order update failed. Please try again.",
                reply_markup=order_menu()
            )
        finally:
            db.close()

    # Delete order
    @bot.message_handler(func=lambda m: m.text == "🗑 Delete Order")
    def delete_order_start(message):
        msg = bot.send_message(
            message.chat.id,
            "Enter Order Number to delete:"
        )
        bot.register_next_step_handler(msg, delete_order_process)

    def delete_order_process(message):
        if cancel_check(message):
            return cancel(message)

        try:
            order_number = int(message.text.strip())
        except ValueError:
            bot.send_message(
                message.chat.id,
                "Invalid Order Number.",
                reply_markup=order_menu()
            )
            return

        db = get_db()
        try:
            order = order_service.find_order(db, order_number)

            if not order:
                bot.send_message(
                    message.chat.id,
                    "Order not found.",
                    reply_markup=order_menu()
                )
                return

            if order.orderStatus != "Pending":
                bot.send_message(
                    message.chat.id,
                    "Only Pending orders can be deleted.",
                    reply_markup=order_menu()
                )
                return

            deleted = order_service.remove_order(db, order_number)

            bot.send_message(
                message.chat.id,
                "Order deleted successfully."
                if deleted else "Order not found.",
                reply_markup=order_menu()
            )

        except ValueError as error:
            bot.send_message(
                message.chat.id,
                str(error),
                reply_markup=order_menu()
            )
        except Exception:
            logger.exception("Order deletion failed")
            bot.send_message(
                message.chat.id,
                "Could not delete order.",
                reply_markup=order_menu()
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