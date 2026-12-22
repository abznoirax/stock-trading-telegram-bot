
from datetime import datetime

from sqlalchemy.orm import Session

from app.repositories import order_repository
from app.repositories import investor_repository
from app.repositories import stock_repository
from app.utils.validators import validate_order

def register_order(db: Session, order_data: dict):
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

    order_data = {
        **order_data,
        "orderDateTime": order_data.get("orderDateTime") or datetime.now(),
    }

    # Create the order
    order = order_repository.create_order(db, order_data)

    # Automatically match the newly created order
    from app.services.matching_engine import match_order

    match_order(db, order.orderNumber)

    # Refresh order status after matching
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


def modify_order(db: Session, order_number: int, update_data: dict):
    order = find_order(db, order_number)

    if order is None:
        return None

    current_data = {
        "orderType": order.orderType,
        "requestedQuantity": order.requestedQuantity,
        "offeredPricePerShare": order.offeredPricePerShare,
        "orderStatus": order.orderStatus,
        "investorID": order.investorID,
        "stockID": order.stockID,
    }

    current_data.update(update_data)

    errors = validate_order(current_data)

    if errors:
        raise ValueError("; ".join(errors))

    return order_repository.update_order(
        db, order_number, update_data
    )


def remove_order(db: Session, order_number: int):
    return order_repository.delete_order(db, order_number)
