
from datetime import datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories import trade_repository
from app.repositories import order_repository
from app.utils.validators import validate_trade


from datetime import datetime

from sqlalchemy import select

from app.models.order import Order
from app.repositories import trade_repository
from app.utils.validators import validate_trade


def register_trade(db, trade_data: dict):
    errors = validate_trade(trade_data)

    if errors:
        raise ValueError("; ".join(errors))

    try:
        buy_order_number = trade_data["buyOrderNumber"]
        sell_order_number = trade_data["sellOrderNumber"]

        if buy_order_number == sell_order_number:
            raise ValueError("Buy and sell orders must be different.")

        # Lock both orders in a consistent order to reduce deadlocks.
        order_numbers = sorted([buy_order_number, sell_order_number])

        statement = (
            select(Order)
            .where(Order.orderNumber.in_(order_numbers))
            .order_by(Order.orderNumber)
            .with_for_update()
        )

        locked_orders = db.scalars(statement).all()

        if len(locked_orders) != 2:
            raise ValueError("Buy or sell order does not exist.")

        orders = {
            order.orderNumber: order
            for order in locked_orders
        }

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
        buy_traded = trade_repository.get_traded_quantity(
            db, buy_order_number
        )

        sell_traded = trade_repository.get_traded_quantity(
            db, sell_order_number
        )

        buy_remaining = buy_order.requestedQuantity - buy_traded
        sell_remaining = sell_order.requestedQuantity - sell_traded

        quantity = trade_data["tradedQuantity"]

        if quantity > buy_remaining:
            raise ValueError("Trade quantity exceeds buy order remaining quantity.")

        if quantity > sell_remaining:
            raise ValueError("Trade quantity exceeds sell order remaining quantity.")

        # Create trade without committing.
        trade = trade_repository.add_trade(db, {
            "tradedQuantity": quantity,
            "executionPricePerShare": trade_data["executionPricePerShare"],
            "tradeDateTime": (
                trade_data.get("tradeDateTime") or datetime.now()
            ),
            "buyOrderNumber": buy_order_number,
            "sellOrderNumber": sell_order_number,
        })

        # Update order statuses.
        buy_remaining -= quantity
        sell_remaining -= quantity

        buy_order.orderStatus = (
            "Filled" if buy_remaining == 0 else "Partially Filled"
        )

        sell_order.orderStatus = (
            "Filled" if sell_remaining == 0 else "Partially Filled"
        )

        # Commit trade and both order updates together.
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
