
from datetime import datetime
from uuid import uuid4

import pytest

from app.database.session import SessionLocal
from app.services.investor_service import (
    register_investor,
    find_investor,
    modify_investor,
    remove_investor,
)


def create_test_data():
    unique_id = uuid4().hex[:10]

    return {
        "firstName": "Reza",
        "lastName": "Ahmadi",
        "birthDate": None,
        "nationalID": unique_id,
        "mobile": "09" + unique_id,
        "email": f"reza_{unique_id}@example.com",
        "accountCreationDate": datetime.now(),
        "accountStatus": "Active",
    }


def test_investor_service():
    with SessionLocal() as db:
        investor_id = None

        try:
            # CREATE
            investor = register_investor(db, create_test_data())
            investor_id = investor.investorID
            print("CREATE: Passed")

            # INVALID CREATE
            invalid_data = create_test_data()
            invalid_data["email"] = "invalid-email"

            with pytest.raises(ValueError):
                register_investor(db, invalid_data)

            print("INVALID CREATE: Passed")

            # READ
            investor = find_investor(db, investor_id)
            assert investor is not None
            print("READ: Passed")

            # VALID UPDATE
            new_email = f"updated_{uuid4().hex[:10]}@example.com"

            investor = modify_investor(
                db,
                investor_id,
                {"email": new_email}
            )

            assert investor.email == new_email
            print("VALID UPDATE: Passed")

            # INVALID UPDATE
            with pytest.raises(ValueError):
                modify_investor(
                    db,
                    investor_id,
                    {"email": "invalid-email"}
                )

            investor = find_investor(db, investor_id)
            assert investor.email == new_email

            print("INVALID UPDATE: Passed")

        finally:
            # CLEANUP
            if investor_id is not None:
                remove_investor(db, investor_id)

            print("CLEANUP: Completed")


if __name__ == "__main__":
    test_investor_service()
