
from sqlalchemy import select

from app.models.order import Order
from app.repositories import trade_repository
from app.services.trade_service import add_trade_without_commit
from app.models.stock import Stock 

def match_order(db, order_number: int):
    incoming_order = db.get(Order, order_number)

    if incoming_order is None:
        raise ValueError("Order does not exist.")

    db.get(
        Stock,
        incoming_order.stockID,
        with_for_update={"key_share": True},
    )

    if incoming_order.orderStatus not in {"Pending", "Partially Filled"}:
        return []

    if incoming_order.orderType not in {"Buy", "Sell"}:
        raise ValueError("Invalid order type.")

    # Find opposite orders for the same stock.
    if incoming_order.orderType == "Buy":
        statement = (
            select(Order)
            .where(
                Order.stockID == incoming_order.stockID,
                Order.orderType == "Sell",
                Order.orderStatus.in_(["Pending", "Partially Filled"]),
                Order.offeredPricePerShare
                <= incoming_order.offeredPricePerShare,
                Order.investorID != incoming_order.investorID,
            )
            .order_by(
                Order.offeredPricePerShare.asc(),
                Order.orderDateTime.asc(),
                Order.orderNumber.asc(),
            )
        )

    else:
        statement = (
            select(Order)
            .where(
                Order.stockID == incoming_order.stockID,
                Order.orderType == "Buy",
                Order.orderStatus.in_(["Pending", "Partially Filled"]),
                Order.offeredPricePerShare
                >= incoming_order.offeredPricePerShare,
                Order.investorID != incoming_order.investorID,
            )
            .order_by(
                Order.offeredPricePerShare.desc(),
                Order.orderDateTime.asc(),
                Order.orderNumber.asc(),
            )
        )

    matching_orders = db.scalars(statement).all()
    created_trades = []

    for opposite_order in matching_orders:
        # Recalculate remaining quantities.
        incoming_traded = trade_repository.get_traded_quantity(
            db, incoming_order.orderNumber
        )
        opposite_traded = trade_repository.get_traded_quantity(
            db, opposite_order.orderNumber
        )

        incoming_remaining = (
            incoming_order.requestedQuantity - incoming_traded
        )
        opposite_remaining = (
            opposite_order.requestedQuantity - opposite_traded
        )

        if incoming_remaining <= 0:
            break

        if opposite_remaining <= 0:
            continue

        trade_quantity = min(
            incoming_remaining,
            opposite_remaining,
        )

        # The older order sets the execution price.
        if incoming_order.orderDateTime <= opposite_order.orderDateTime:
            execution_price = incoming_order.offeredPricePerShare
        else:
            execution_price = opposite_order.offeredPricePerShare

        if incoming_order.orderType == "Buy":
            buy_order = incoming_order
            sell_order = opposite_order
        else:
            buy_order = opposite_order
            sell_order = incoming_order

        trade = add_trade_without_commit(db, {
            "tradedQuantity": trade_quantity,
            "executionPricePerShare": execution_price,
            "buyOrderNumber": buy_order.orderNumber,
            "sellOrderNumber": sell_order.orderNumber,
        })

        created_trades.append(trade)

    return created_trades
