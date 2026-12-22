import re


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
