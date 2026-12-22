import re
from decimal import Decimal

def validate_investor(data: dict):
    errors = []

    if not data.get("firstName"):
        errors.append("First name is required.")

    if not data.get("lastName"):
        errors.append("Last name is required.")

    email = data.get("email", "")
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        errors.append("Invalid email address.")

    mobile = data.get("mobile", "")
    if mobile and not re.match(r"^09\d{9}$", mobile):
        errors.append("Invalid mobile number.")

    national_id = data.get("nationalID", "")
    if national_id and not re.match(r"^\d{10}$", national_id):
        errors.append("National ID must contain 10 digits.")

    return errors



def validate_stock(data: dict):
    errors = []

    if not data.get("companyName"):
        errors.append("Company name is required.")

    ticker = data.get("ticker", "")
    if not isinstance(ticker, str) or not ticker.strip():
        errors.append("Ticker is required.")
    elif not ticker.isalnum():
        errors.append("Ticker must contain only letters and numbers.")

    if not data.get("marketName"):
        errors.append("Market name is required.")

    if not data.get("industryGroup"):
        errors.append("Industry group is required.")

    price = data.get("lastTradePrice")
    if price is None:
        errors.append("Last trade price is required.")
    elif not isinstance(price, (int, float)) or price < 0:
        errors.append("Last trade price must be a non-negative number.")

    if data.get("tradingStatus") not in {"Active", "Suspended", "Inactive"}:
        errors.append("Invalid trading status.")

    return errors




def validate_order(data: dict):
    errors = []

    if data.get("orderType") not in {"Buy", "Sell"}:
        errors.append("Order type must be Buy or Sell.")

    quantity = data.get("requestedQuantity")
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        errors.append("Requested quantity must be a positive integer.")

    price = data.get("offeredPricePerShare")
    if (
        not isinstance(price, (int, float))
        or isinstance(price, bool)
        or price <= 0
    ):
        errors.append("Offered price must be a positive number.")

    if data.get("orderStatus") not in {
        "Pending", "Partially Filled", "Filled", "Cancelled"
    }:
        errors.append("Invalid order status.")

    if not data.get("investorID"):
        errors.append("Investor ID is required.")

    if not data.get("stockID"):
        errors.append("Stock ID is required.")

    return errors


def validate_trade(data: dict):
    errors = []

    quantity = data.get("tradedQuantity")
    if (
        not isinstance(quantity, int)
        or isinstance(quantity, bool)
        or quantity <= 0
    ):
        errors.append("Traded quantity must be a positive integer.")

    price = data.get("executionPricePerShare")
    if (
        not isinstance(price, (int, float, Decimal))
        or isinstance(price, bool)
        or price <= 0
    ):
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

