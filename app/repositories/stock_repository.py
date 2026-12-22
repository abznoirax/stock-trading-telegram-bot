
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.stock import Stock


def create_stock(db: Session, stock_data: dict):
    stock = Stock(**stock_data)

    try:
        db.add(stock)
        db.commit()
        db.refresh(stock)
        return stock
    except Exception:
        db.rollback()
        raise


def get_stock(db: Session, stock_id: int):
    return db.get(Stock, stock_id)


def get_all_stocks(db: Session):
    statement = select(Stock)
    return db.scalars(statement).all()


def update_stock(db: Session, stock_id: int, update_data: dict):
    stock = get_stock(db, stock_id)

    if stock is None:
        return None

    try:
        for key, value in update_data.items():
            if hasattr(stock, key):
                setattr(stock, key, value)

        db.commit()
        db.refresh(stock)
        return stock
    except Exception:
        db.rollback()
        raise


def delete_stock(db: Session, stock_id: int):
    stock = get_stock(db, stock_id)

    if stock is None:
        return False

    try:
        db.delete(stock)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise
