
from datetime import datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories import trade_repository
from app.repositories import order_repository
from app.utils.validators import validate_trade


def register_trade(db: Session, trade_data: dict):
    errors = validate_trade(trade_data)

    if errors:
        raise ValueError("; ".join(errors))

    buy_order = order_repository.get_order(
        db, trade_data["buyOrderNumber"]
    )

    sell_order = order_repository.get_order(
        db, trade_data["sellOrderNumber"]
    )

    if buy_order is None:
        raise ValueError("Buy order does not exist.")

    if sell_order is None:
        raise ValueError("Sell order does not exist.")

    if buy_order.orderType != "Buy":
        raise ValueError("First order must be a Buy order.")

    if sell_order.orderType != "Sell":
        raise ValueError("Second order must be a Sell order.")

    if buy_order.stockID != sell_order.stockID:
        raise ValueError("Both orders must belong to the same stock.")

    allowed_statuses = {"Pending", "Partially Filled"}

    if buy_order.orderStatus not in allowed_statuses:
        raise ValueError("Buy order is not available for trading.")

    if sell_order.orderStatus not in allowed_statuses:
        raise ValueError("Sell order is not available for trading.")

    quantity = trade_data["tradedQuantity"]

    buy_traded = trade_repository.get_traded_quantity(
        db, buy_order.orderNumber
    )

    sell_traded = trade_repository.get_traded_quantity(
        db, sell_order.orderNumber
    )

    buy_remaining = buy_order.requestedQuantity - buy_traded
    sell_remaining = sell_order.requestedQuantity - sell_traded

    if quantity > buy_remaining:
        raise ValueError("Trade quantity exceeds remaining buy quantity.")

    if quantity > sell_remaining:
        raise ValueError("Trade quantity exceeds remaining sell quantity.")

    trade_data = {
        **trade_data,
        "tradeDateTime": trade_data.get("tradeDateTime", datetime.now()),
    }

    trade = trade_repository.create_trade(db, trade_data)

    # Update order statuses after successful trade creation.
    for order, traded_before in (
        (buy_order, buy_traded),
        (sell_order, sell_traded),
    ):
        total_traded = traded_before + quantity

        if total_traded == order.requestedQuantity:
            order.orderStatus = "Filled"
        else:
            order.orderStatus = "Partially Filled"

    db.commit()

    return trade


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
