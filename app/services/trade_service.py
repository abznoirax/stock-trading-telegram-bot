from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.order import Order
from app.repositories import trade_repository
from app.utils.validators import validate_trade
from app.models.stock import Stock

def add_trade_without_commit(db: Session, trade_data: dict):
    """معامله رو می‌سازه ولی commit نمی‌کنه؛ commit و rollback با صدازننده است."""
    errors = validate_trade(trade_data)

    if errors:
        raise ValueError("; ".join(errors))

    buy_order_number = trade_data["buyOrderNumber"]
    sell_order_number = trade_data["sellOrderNumber"]

    # Lock both orders in a consistent order to reduce deadlocks.
    order_numbers = sorted([buy_order_number, sell_order_number])

    order = db.get(Order, buy_order_number)
    if order is None:
        raise ValueError("Buy or sell order does not exist.")

    stock = db.get(Stock, order.stockID, with_for_update={"key_share": True})

    statement = (
        select(Order)
        .where(Order.orderNumber.in_(order_numbers))
        .order_by(Order.orderNumber)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    locked_orders = db.scalars(statement).all()

    if len(locked_orders) != 2:
        raise ValueError("Buy or sell order does not exist.")

    orders = {order.orderNumber: order for order in locked_orders}

    buy_order = orders[buy_order_number]
    sell_order = orders[sell_order_number]

    if buy_order.orderType != "Buy":
        raise ValueError("First order must be a Buy order.")

    if sell_order.orderType != "Sell":
        raise ValueError("Second order must be a Sell order.")

    if buy_order.stockID != sell_order.stockID:
        raise ValueError("Orders must belong to the same stock.")

    allowed_statuses = {"Pending", "Partially Filled"}

    if buy_order.orderStatus not in allowed_statuses:
        raise ValueError("Buy order is not available.")

    if sell_order.orderStatus not in allowed_statuses:
        raise ValueError("Sell order is not available.")

    # Calculate remaining quantities while orders are locked.
    buy_remaining = (
        buy_order.requestedQuantity
        - trade_repository.get_traded_quantity(db, buy_order_number)
    )
    sell_remaining = (
        sell_order.requestedQuantity
        - trade_repository.get_traded_quantity(db, sell_order_number)
    )

    quantity = trade_data["tradedQuantity"]

    if quantity > buy_remaining:
        raise ValueError("Trade quantity exceeds buy order remaining quantity.")

    if quantity > sell_remaining:
        raise ValueError("Trade quantity exceeds sell order remaining quantity.")

    trade = trade_repository.add_trade(db, {
        "tradedQuantity": quantity,
        "executionPricePerShare": trade_data["executionPricePerShare"],
        "tradeDateTime": trade_data.get("tradeDateTime") or datetime.now(),
        "buyOrderNumber": buy_order_number,
        "sellOrderNumber": sell_order_number,
    })

    # Update order statuses.
    buy_order.orderStatus = (
        "Filled" if quantity == buy_remaining else "Partially Filled"
    )
    sell_order.orderStatus = (
        "Filled" if quantity == sell_remaining else "Partially Filled"
    )

    stock.lastTradePrice = trade_data["executionPricePerShare"]

    db.flush()
    return trade


def register_trade(db: Session, trade_data: dict):
    try:
        trade = add_trade_without_commit(db, trade_data)
        db.commit()
        db.refresh(trade)
        return trade
    except Exception:
        db.rollback()
        raise


def find_trade(db: Session, trade_id: int):
    return trade_repository.get_trade(db, trade_id)


def list_trades(db: Session):
    return trade_repository.get_all_trades(db)


def list_order_trades(db: Session, order_number: int):
    return trade_repository.get_trades_by_order(db, order_number)


def remove_trade(db: Session, trade_id: int):
    raise NotImplementedError(
        "Trade deletion requires order status recalculation. "
        "We will implement it separately."
    )