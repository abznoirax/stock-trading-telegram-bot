from sqlalchemy.orm import Session

from app.repositories import investor_repository
from app.utils.validators import validate_investor

from datetime import datetime


def register_investor(db, investor_data: dict):
    errors = validate_investor(investor_data)

    if errors:
        raise ValueError("; ".join(errors))

    investor_data = {
        **investor_data,
        "accountCreationDate": (
            investor_data.get("accountCreationDate") or datetime.now()
        ),
    }

    return investor_repository.create_investor(db, investor_data)


def find_investor(db: Session, investor_id: int):
    return investor_repository.get_investor(db, investor_id)


def list_investors(db: Session):
    return investor_repository.get_all_investors(db)


def modify_investor(db: Session, investor_id: int, update_data: dict):
    investor = investor_repository.get_investor(db, investor_id)

    if investor is None:
        return None

    current_data = {
        "firstName": investor.firstName,
        "lastName": investor.lastName,
        "email": investor.email,
        "mobile": investor.mobile,
        "nationalID": investor.nationalID,
    }

    current_data.update(update_data)

    errors = validate_investor(current_data)

    if errors:
        raise ValueError("; ".join(errors))

    return investor_repository.update_investor(
        db, investor_id, update_data
    )


def remove_investor(db: Session, investor_id: int):
    return investor_repository.delete_investor(db, investor_id)