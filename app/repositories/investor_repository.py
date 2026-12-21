
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investor import Investor


def create_investor(db: Session, investor_data: dict):
    investor = Investor(**investor_data)

    try:
        db.add(investor)
        db.commit()
        db.refresh(investor)
        return investor
    except Exception:
        db.rollback()
        raise


def get_investor(db: Session, investor_id: int):
    return db.get(Investor, investor_id)


def get_all_investors(db: Session):
    statement = select(Investor)
    return db.scalars(statement).all()


def update_investor(db: Session, investor_id: int, update_data: dict):
    investor = get_investor(db, investor_id)

    if investor is None:
        return None

    try:
        for key, value in update_data.items():
            if hasattr(investor, key):
                setattr(investor, key, value)

        db.commit()
        db.refresh(investor)
        return investor

    except Exception:
        db.rollback()
        raise


def delete_investor(db: Session, investor_id: int):
    investor = get_investor(db, investor_id)

    if investor is None:
        return False

    try:
        db.delete(investor)
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise
