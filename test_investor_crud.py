
from datetime import datetime

from app.database.session import SessionLocal
from app.repositories.investor_repository import (
    create_investor,
    get_investor,
    get_all_investors,
    update_investor,
    delete_investor
)


def main():
    with SessionLocal() as db:

        # CREATE
        investor = create_investor(db, {
            "firstName": "Ali",
            "lastName": "Ahmadi",
            "birthDate": None,
            "nationalID": "1234567890",
            "mobile": "09120000000",
            "email": "ali@example.com",
            "accountCreationDate": datetime.now(),
            "accountStatus": "Active"
        })

        print("Created:", investor.investorID)

        # READ
        investor = get_investor(db, investor.investorID)
        print("Read:", investor.firstName, investor.lastName)

        # UPDATE
        investor = update_investor(
            db,
            investor.investorID,
            {"accountStatus": "Inactive"}
        )
        print("Updated:", investor.accountStatus)

        # READ ALL
        investors = get_all_investors(db)
        print("Total investors:", len(investors))

        # DELETE
        result = delete_investor(db, investor.investorID)
        print("Deleted:", result)


if __name__ == "__main__":
    main()
