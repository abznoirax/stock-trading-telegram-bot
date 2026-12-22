from sqlalchemy.orm import Session

from app.repositories import investor_repository
from app.utils.validators import validate_investor


def register_investor(db: Session, investor_data: dict):
    errors = validate_investor(investor_data)

    if errors:
        raise ValueError("; ".join(errors))

    return investor_repository.create_investor(db, investor_data)


def find_investor(db: Session, investor_id: int):
    return investor_repository.get_investor(db, investor_id)


def list_investors(db: Session):
    return investor_repository.get_all_investors(db)


def modify_investor(db: Session, investor_id: int, update_data: dict):
    return investor_repository.update_investor(
        db, investor_id, update_data
    )


def remove_investor(db: Session, investor_id: int):
    return investor_repository.delete_investor(db, investor_id)