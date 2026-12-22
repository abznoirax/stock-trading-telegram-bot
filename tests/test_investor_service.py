from datetime import datetime

from app.database.session import SessionLocal
from app.services.investor_service import register_investor


def main():
    with SessionLocal() as db:
        investor_data = {
            "firstName": "Reza",
            "lastName": "Ahmadi",
            "birthDate": None,
            "nationalID": "1234567891",
            "mobile": "09121111111",
            # "email": "reza@example.com",
            "email": "invalid-email",
            "accountCreationDate": datetime.now(),
            "accountStatus": "Active"
        }

        try:
            investor = register_investor(db, investor_data)
            print("Investor registered:", investor.investorID)

        except ValueError as error:
            print("Validation error:", error)


if __name__ == "__main__":
    main()