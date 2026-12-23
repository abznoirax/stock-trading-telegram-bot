
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.order import Order


def add_order(db: Session, order_data: dict):
    order = Order(**order_data)
    db.add(order)
    db.flush()  # orderNumber ساخته میشه
    return order

def create_order(db: Session, order_data: dict):
    order = Order(**order_data)

    try:
        db.add(order)
        db.commit()
        db.refresh(order)
        return order
    except Exception:
        db.rollback()
        raise


def get_order(db: Session, order_number: int):
    return db.get(Order, order_number)


def get_all_orders(db: Session):
    statement = select(Order)
    return db.scalars(statement).all()


def get_orders_by_investor(db: Session, investor_id: int):
    statement = select(Order).where(
        Order.investorID == investor_id
    )
    return db.scalars(statement).all()


def get_orders_by_stock(db: Session, stock_id: int):
    statement = select(Order).where(
        Order.stockID == stock_id
    )
    return db.scalars(statement).all()


def update_order(db: Session, order_number: int, update_data: dict):
    order = get_order(db, order_number)

    if order is None:
        return None

    try:
        for key, value in update_data.items():
            if hasattr(order, key):
                setattr(order, key, value)

        db.commit()
        db.refresh(order)
        return order
    except Exception:
        db.rollback()
        raise


def delete_order(db: Session, order_number: int):
    order = get_order(db, order_number)

    if order is None:
        return False

    try:
        db.delete(order)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise
