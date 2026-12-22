
from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from app.models.trade import Trade


def create_trade(db: Session, trade_data: dict):
    trade = Trade(**trade_data)

    try:
        db.add(trade)
        db.commit()
        db.refresh(trade)
        return trade
    except Exception:
        db.rollback()
        raise


def get_trade(db: Session, trade_id: int):
    return db.get(Trade, trade_id)


def get_all_trades(db: Session):
    statement = select(Trade).order_by(Trade.tradeDateTime.desc())
    return db.scalars(statement).all()


def get_trades_by_order(db: Session, order_number: int):
    statement = select(Trade).where(
        or_(
            Trade.buyOrderNumber == order_number,
            Trade.sellOrderNumber == order_number
        )
    )
    return db.scalars(statement).all()


def get_traded_quantity(db: Session, order_number: int):
    statement = select(
        func.coalesce(func.sum(Trade.tradedQuantity), 0)
    ).where(
        or_(
            Trade.buyOrderNumber == order_number,
            Trade.sellOrderNumber == order_number
        )
    )

    return db.scalar(statement)


def delete_trade(db: Session, trade_id: int):
    trade = get_trade(db, trade_id)

    if trade is None:
        return False

    try:
        db.delete(trade)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


def add_trade(db, trade_data):
    trade = Trade(**trade_data)
    db.add(trade)
    db.flush()
    return trade