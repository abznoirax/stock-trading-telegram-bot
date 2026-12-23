
from datetime import datetime

from sqlalchemy.orm import Session

from app.repositories import order_repository
from app.repositories import investor_repository
from app.repositories import stock_repository
from app.utils.validators import validate_order
from app.repositories import trade_repository


EDITABLE_FIELDS = {"requestedQuantity", "offeredPricePerShare"}


def register_order(db: Session, order_data: dict):
    order_data = {
        **order_data,
        "orderStatus": order_data.get("orderStatus") or "Pending",
        "orderDateTime": order_data.get("orderDateTime") or datetime.now(),
    }

    errors = validate_order(order_data)

    if errors:
        raise ValueError("; ".join(errors))

    investor = investor_repository.get_investor(
        db, order_data["investorID"]
    )

    if investor is None:
        raise ValueError("Investor does not exist.")

    stock = stock_repository.get_stock(
        db, order_data["stockID"]
    )

    if stock is None:
        raise ValueError("Stock does not exist.")

    if investor.accountStatus != "Active":
        raise ValueError("Investor account is not active.")

    if stock.tradingStatus != "Active":
        raise ValueError("Stock is not available for trading.")

    from app.services.matching_engine import match_order

    try:
        order = order_repository.add_order(db, order_data)
        match_order(db, order.orderNumber)
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(order)
    return order


def find_order(db: Session, order_number: int):
    return order_repository.get_order(db, order_number)


def list_orders(db: Session):
    return order_repository.get_all_orders(db)


def list_investor_orders(db: Session, investor_id: int):
    return order_repository.get_orders_by_investor(db, investor_id)


def list_stock_orders(db: Session, stock_id: int):
    return order_repository.get_orders_by_stock(db, stock_id)



def _ensure_pending(db: Session, order):
    traded = trade_repository.get_traded_quantity(db, order.orderNumber)

    if order.orderStatus != "Pending" or traded > 0:
        raise ValueError("Only pending orders with no trades can be changed.")


def modify_order(db: Session, order_number: int, update_data: dict):
    order = find_order(db, order_number)

    if order is None:
        return None

    _ensure_pending(db, order)

    if set(update_data) - EDITABLE_FIELDS:
        raise ValueError("Only quantity and price can be changed.")

    current_data = {
        "orderType": order.orderType,
        "requestedQuantity": order.requestedQuantity,
        "offeredPricePerShare": order.offeredPricePerShare,
        "orderStatus": order.orderStatus,
        "investorID": order.investorID,
        "stockID": order.stockID,
        **update_data,
    }

    errors = validate_order(current_data)

    if errors:
        raise ValueError("; ".join(errors))

    if order.investor.accountStatus != "Active":
        raise ValueError("Investor account is not active.")

    if order.stock.tradingStatus != "Active":
        raise ValueError("Stock is not available for trading.")

    from app.services.matching_engine import match_order

    try:
        for key, value in update_data.items():
            setattr(order, key, value)

        order.orderDateTime = datetime.now()
        
        db.flush()
        match_order(db, order.orderNumber)  # تطبیق دوباره با مقدار جدید
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(order)
    return order


def remove_order(db: Session, order_number: int):
    order = find_order(db, order_number)

    if order is None:
        return False

    _ensure_pending(db, order)

    return order_repository.delete_order(db, order_number)
