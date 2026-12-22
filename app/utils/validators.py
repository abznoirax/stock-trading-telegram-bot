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