from datetime import datetime
from sqlalchemy.exc import IntegrityError

from app.database.session import SessionLocal
from app.services import investor_service
from app.keyboards.investor_keyboard import investor_menu
from app.keyboards.main_keyboard import main_menu

import logging

logger = logging.getLogger(__name__)

def register_investor_handlers(bot):

    def get_db():
        return SessionLocal()

    def show_investor(investor):
        return (
            f"ID: {investor.investorID}\n"
            f"Name: {investor.firstName} {investor.lastName}\n"
            f"Email: {investor.email}\n"
            f"Mobile: {investor.mobile or '-'}\n"
            f"National ID: {investor.nationalID or '-'}\n"
            f"Status: {investor.accountStatus}"
        )

    def cancel_check(message):
        return message.text.strip().lower() in ["/cancel", "cancel"]

    # Investor menu
    @bot.message_handler(func=lambda m: m.text == "👤 Investors")
    def open_investor_menu(message):
        bot.send_message(
            message.chat.id,
            "Investor Management",
            reply_markup=investor_menu()
        )

    # List investors
    @bot.message_handler(func=lambda m: m.text == "📋 List Investors")
    def list_investors(message):
        db = get_db()
        try:
            investors = investor_service.list_investors(db)

            if not investors:
                bot.send_message(message.chat.id, "No investors found.")
                return

            for investor in investors:
                bot.send_message(
                    message.chat.id,
                    show_investor(investor)
                )
        finally:
            db.close()

    # Find investor
    @bot.message_handler(func=lambda m: m.text == "🔍 Find Investor")
    def find_investor_start(message):
        msg = bot.send_message(message.chat.id, "Enter Investor ID:")
        bot.register_next_step_handler(msg, find_investor_process)

    def find_investor_process(message):
        if cancel_check(message):
            bot.send_message(message.chat.id, "Cancelled.", reply_markup=investor_menu())
            return

        try:
            investor_id = int(message.text)
            db = get_db()
            try:
                investor = investor_service.find_investor(db, investor_id)
            finally:
                db.close()

            if investor:
                bot.send_message(message.chat.id, show_investor(investor))
            else:
                bot.send_message(message.chat.id, "Investor not found.")

        except ValueError:
            bot.send_message(message.chat.id, "Please enter a valid numeric ID.")

        bot.send_message(
            message.chat.id,
            "Investor menu:",
            reply_markup=investor_menu()
        )

    # Add investor
    @bot.message_handler(func=lambda m: m.text == "➕ Add Investor")
    def add_investor_start(message):
        msg = bot.send_message(message.chat.id, "Enter first name:")
        bot.register_next_step_handler(msg, get_first_name)

    def get_first_name(message):
        if cancel_check(message):
            return cancel(message)

        data = {"firstName": message.text.strip()}
        msg = bot.send_message(message.chat.id, "Enter last name:")
        bot.register_next_step_handler(msg, get_last_name, data)

    def get_last_name(message, data):
        if cancel_check(message):
            return cancel(message)

        data["lastName"] = message.text.strip()
        msg = bot.send_message(message.chat.id, "Enter email:")
        bot.register_next_step_handler(msg, get_email, data)

    def get_email(message, data):
        if cancel_check(message):
            return cancel(message)

        data["email"] = message.text.strip()
        msg = bot.send_message(message.chat.id, "Enter mobile (or - to skip):")
        bot.register_next_step_handler(msg, get_mobile, data)

    def get_mobile(message, data):
        if cancel_check(message):
            return cancel(message)

        data["mobile"] = None if message.text.strip() == "-" else message.text.strip()
        msg = bot.send_message(message.chat.id, "Enter national ID (or - to skip):")
        bot.register_next_step_handler(msg, get_national_id, data)

    def get_national_id(message, data):
        if cancel_check(message):
            return cancel(message)

        data["nationalID"] = (
            None if message.text.strip() == "-" else message.text.strip()
        )
        msg = bot.send_message(
            message.chat.id,
            "Enter birth date (YYYY-MM-DD) or - to skip:"
        )
        bot.register_next_step_handler(msg, get_birth_date, data)

    def get_birth_date(message, data):
        if cancel_check(message):
            return cancel(message)

        value = message.text.strip()

        try:
            data["birthDate"] = (
                None if value == "-" else datetime.strptime(value, "%Y-%m-%d").date()
            )
        except ValueError:
            msg = bot.send_message(
                message.chat.id,
                "Invalid date. Enter YYYY-MM-DD or - to skip:"
            )
            bot.register_next_step_handler(msg, get_birth_date, data)
            return

        msg = bot.send_message(
            message.chat.id,
            "Select account status (Active / Inactive):"
        )
        bot.register_next_step_handler(msg, get_account_status, data)

    def get_account_status(message, data):
        if cancel_check(message):
            return cancel(message)

        status = message.text.strip().capitalize()

        if status not in ("Active", "Inactive"):
            msg = bot.send_message(
                message.chat.id,
                "Enter Active or Inactive:"
            )
            bot.register_next_step_handler(msg, get_account_status, data)
            return

        data["accountStatus"] = status

        db = get_db()
        try:
            investor = investor_service.register_investor(db, data)
            bot.send_message(
                message.chat.id,
                f"Investor created successfully!\n\n{show_investor(investor)}",
                reply_markup=investor_menu()
            )
        except ValueError as error:
            bot.send_message(
                message.chat.id,
                f"Could not create investor.\n{error}",
                reply_markup=investor_menu()
            )
        except IntegrityError:
            bot.send_message(
                message.chat.id,
                "Could not create investor. This email, mobile or national ID already exists, or the data is invalid.",
                reply_markup=investor_menu()
            )
        except Exception:
            logger.exception("Investor creation failed")
            bot.send_message(
                message.chat.id,
                "Could not create investor. Please try again.",
                reply_markup=investor_menu()
            )
        finally:
            db.close()

    # Update investor
    @bot.message_handler(func=lambda m: m.text == "✏️ Update Investor")
    def update_investor_start(message):
        msg = bot.send_message(message.chat.id, "Enter Investor ID to update:")
        bot.register_next_step_handler(msg, update_investor_process)

    def update_investor_process(message):
        if cancel_check(message):
            return cancel(message)

        try:
            investor_id = int(message.text.strip())
        except ValueError:
            bot.send_message(message.chat.id, "Invalid ID.", reply_markup=investor_menu())
            return

        db = get_db()
        try:
            investor = investor_service.find_investor(db, investor_id)
        finally:
            db.close()

        if not investor:
            bot.send_message(message.chat.id, "Investor not found.", reply_markup=investor_menu())
            return

        data = {}
        msg = bot.send_message(
            message.chat.id,
            "Enter new first name (or - to keep current):"
        )
        bot.register_next_step_handler(msg, update_first_name, investor_id, data)

    def update_first_name(message, investor_id, data):
        if cancel_check(message):
            return cancel(message)

        if message.text.strip() != "-":
            data["firstName"] = message.text.strip()

        msg = bot.send_message(message.chat.id, "Enter new last name (or - to keep current):")
        bot.register_next_step_handler(msg, update_last_name, investor_id, data)

    def update_last_name(message, investor_id, data):
        if cancel_check(message):
            return cancel(message)

        if message.text.strip() != "-":
            data["lastName"] = message.text.strip()

        msg = bot.send_message(message.chat.id, "Enter new email (or - to keep current):")
        bot.register_next_step_handler(msg, update_email, investor_id, data)

    def update_email(message, investor_id, data):
        if cancel_check(message):
            return cancel(message)

        if message.text.strip() != "-":
            data["email"] = message.text.strip()

        msg = bot.send_message(message.chat.id, "Enter new mobile (or - to keep current):")
        bot.register_next_step_handler(msg, update_mobile, investor_id, data)

    def update_mobile(message, investor_id, data):
        if cancel_check(message):
            return cancel(message)

        if message.text.strip() != "-":
            data["mobile"] = message.text.strip() or None

        msg = bot.send_message(message.chat.id, "Enter new national ID (or - to keep current):")
        bot.register_next_step_handler(msg, update_national_id, investor_id, data)

    def update_national_id(message, investor_id, data):
        if cancel_check(message):
            return cancel(message)

        if message.text.strip() != "-":
            data["nationalID"] = message.text.strip() or None

        db = get_db()
        try:
            investor = investor_service.modify_investor(db, investor_id, data)

            if investor:
                bot.send_message(
                    message.chat.id,
                    f"Investor updated!\n\n{show_investor(investor)}",
                    reply_markup=investor_menu()
                )
            else:
                bot.send_message(
                    message.chat.id,
                    "Investor not found.",
                    reply_markup=investor_menu()
                )

        except ValueError as error:
            bot.send_message(
                message.chat.id,
                f"Could not create investor.\n{error}",
                reply_markup=investor_menu()
            )
        except IntegrityError:
            bot.send_message(
                message.chat.id,
                "Could not create investor. This email, mobile or national ID already exists, or the data is invalid.",
                reply_markup=investor_menu()
            )
        except Exception:
            logger.exception("Investor creation failed")
            bot.send_message(
                message.chat.id,
                "Could not create investor. Please try again.",
                reply_markup=investor_menu()
            )
        finally:
            db.close()

    # Delete investor
    @bot.message_handler(func=lambda m: m.text == "🗑 Delete Investor")
    def delete_investor_start(message):
        msg = bot.send_message(message.chat.id, "Enter Investor ID to delete:")
        bot.register_next_step_handler(msg, delete_investor_process)

    def delete_investor_process(message):
        if cancel_check(message):
            return cancel(message)

        try:
            investor_id = int(message.text.strip())
        except ValueError:
            bot.send_message(message.chat.id, "Invalid ID.", reply_markup=investor_menu())
            return

        db = get_db()
        try:
            deleted = investor_service.remove_investor(db, investor_id)
            bot.send_message(
                message.chat.id,
                "Investor deleted." if deleted else "Investor not found.",
                reply_markup=investor_menu()
            )
        except Exception:
            logger.exception("Investor deletion failed")
            bot.send_message(
                message.chat.id,
                "Could not delete investor. They may have related orders.",
                reply_markup=investor_menu()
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

    def cancel(message):
        bot.send_message(
            message.chat.id,
            "Operation cancelled.",
            reply_markup=investor_menu()
        )