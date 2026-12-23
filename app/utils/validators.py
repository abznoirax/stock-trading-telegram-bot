import math
import re
from decimal import Decimal


ORDER_STATUSES = {"Pending", "Partially Filled", "Filled", "Cancelled"}
STOCK_STATUSES = {"Active", "Suspended", "Inactive"}


def _is_blank(value) -> bool:
    return not isinstance(value, str) or not value.strip()


def _is_number(value) -> bool:
    # bool is a subclass of int, so it has to be excluded explicitly.
    return (
        isinstance(value, (int, float, Decimal))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _is_positive_int(value) -> bool:
    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value > 0
    )


def validate_investor(data: dict):
    errors = []

    if _is_blank(data.get("firstName")):
        errors.append("First name is required.")

    if _is_blank(data.get("lastName")):
        errors.append("Last name is required.")

    email = data.get("email") or ""
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        errors.append("Invalid email address.")

    # [0-9] instead of \d, so Persian/Arabic digits are rejected.
    mobile = data.get("mobile")
    if mobile and not re.fullmatch(r"09[0-9]{9}", mobile):
        errors.append("Invalid mobile number.")

    national_id = data.get("nationalID")
    if national_id and not re.fullmatch(r"[0-9]{10}", national_id):
        errors.append("National ID must contain 10 digits.")

    return errors


def validate_stock(data: dict):
    errors = []

    if _is_blank(data.get("companyName")):
        errors.append("Company name is required.")

    ticker = data.get("ticker")
    if _is_blank(ticker):
        errors.append("Ticker is required.")
    elif not ticker.isalnum():
        errors.append("Ticker must contain only letters and numbers.")

    if _is_blank(data.get("marketName")):
        errors.append("Market name is required.")

    if _is_blank(data.get("industryGroup")):
        errors.append("Industry group is required.")

    price = data.get("lastTradePrice")
    if price is None:
        errors.append("Last trade price is required.")
    elif not _is_number(price) or price < 0:
        errors.append("Last trade price must be a non-negative number.")

    if data.get("tradingStatus") not in STOCK_STATUSES:
        errors.append("Invalid trading status.")

    return errors


def validate_order(data: dict):
    errors = []

    if data.get("orderType") not in {"Buy", "Sell"}:
        errors.append("Order type must be Buy or Sell.")

    if not _is_positive_int(data.get("requestedQuantity")):
        errors.append("Requested quantity must be a positive integer.")

    price = data.get("offeredPricePerShare")
    if not _is_number(price) or price <= 0:
        errors.append("Offered price must be a positive number.")

    if data.get("orderStatus") not in ORDER_STATUSES:
        errors.append("Invalid order status.")

    if not data.get("investorID"):
        errors.append("Investor ID is required.")

    if not data.get("stockID"):
        errors.append("Stock ID is required.")

    return errors


def validate_trade(data: dict):
    errors = []

    if not _is_positive_int(data.get("tradedQuantity")):
        errors.append("Traded quantity must be a positive integer.")

    price = data.get("executionPricePerShare")
    if not _is_number(price) or price <= 0:
        errors.append("Execution price must be a positive number.")

    buy_order = data.get("buyOrderNumber")
    sell_order = data.get("sellOrderNumber")

    if not buy_order:
        errors.append("Buy order number is required.")

    if not sell_order:
        errors.append("Sell order number is required.")

    if buy_order and sell_order and buy_order == sell_order:
        errors.append("Buy and sell orders must be different.")

    return errors