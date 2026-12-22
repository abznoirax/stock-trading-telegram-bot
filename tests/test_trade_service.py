
from datetime import datetime
from uuid import uuid4

import pytest

from app.database.session import SessionLocal
from app.services.investor_service import register_investor, remove_investor
from app.services.stock_service import register_stock, remove_stock
from app.services.order_service import register_order, remove_order
from app.services.trade_service import (
    register_trade,
    find_trade,
    list_trades,
    list_order_trades,
)
from app.repositories.trade_repository import delete_trade


def test_trade_service():
    with SessionLocal() as db:
        investor_id = None
        stock_id = None
        buy_id = None
        sell_id = None
        trade_id = None

        try:
            # CREATE INVESTOR
            unique_id = str(uuid4().int)[:10]

            investor = register_investor(db, {
                "firstName": "Test",
                "lastName": "Investor",
                "birthDate": None,
                "nationalID": unique_id,
                "mobile": "09" + unique_id[:9],
                "email": f"trade_{unique_id}@example.com",
                "accountCreationDate": datetime.now(),
                "accountStatus": "Active",
            })
            investor_id = investor.investorID

            # CREATE STOCK
            stock = register_stock(db, {
                "companyName": "Trade Test Company",
                "ticker": f"T{uuid4().hex[:5].upper()}",
                "marketName": "NASDAQ",
                "industryGroup": "Technology",
                "lastTradePrice": 100.0,
                "tradingStatus": "Active",
            })
            stock_id = stock.stockID

            # CREATE BUY ORDER
            buy_order = register_order(db, {
                "orderType": "Buy",
                "requestedQuantity": 10,
                "offeredPricePerShare": 100.0,
                "orderStatus": "Pending",
                "investorID": investor_id,
                "stockID": stock_id,
            })
            buy_id = buy_order.orderNumber

            # CREATE SELL ORDER
            sell_order = register_order(db, {
                "orderType": "Sell",
                "requestedQuantity": 10,
                "offeredPricePerShare": 100.0,
                "orderStatus": "Pending",
                "investorID": investor_id,
                "stockID": stock_id,
            })
            sell_id = sell_order.orderNumber

            # CREATE TRADE
            trade = register_trade(db, {
                "tradedQuantity": 6,
                "executionPricePerShare": 100.0,
                "buyOrderNumber": buy_id,
                "sellOrderNumber": sell_id,
            })
            trade_id = trade.tradeID

            print("CREATE: Passed")

            # READ
            trade = find_trade(db, trade_id)
            assert trade is not None
            print("READ: Passed")

            # TOTAL AMOUNT
            assert float(trade.totalAmount) == 600.0
            print("TOTAL AMOUNT: Passed")

            # LIST TRADES
            assert len(list_trades(db)) >= 1
            assert len(list_order_trades(db, buy_id)) == 1
            print("LIST: Passed")

            # ORDER STATUS
            assert buy_order.orderStatus == "Partially Filled"
            assert sell_order.orderStatus == "Partially Filled"
            print("ORDER STATUS: Passed")

            # OVERFILL VALIDATION
            with pytest.raises(ValueError):
                register_trade(db, {
                    "tradedQuantity": 5,
                    "executionPricePerShare": 100.0,
                    "buyOrderNumber": buy_id,
                    "sellOrderNumber": sell_id,
                })

            print("OVERFILL VALIDATION: Passed")

        finally:
            # Remove trade before deleting its orders.
            if trade_id is not None:
                delete_trade(db, trade_id)

            if buy_id is not None:
                remove_order(db, buy_id)

            if sell_id is not None:
                remove_order(db, sell_id)

            if stock_id is not None:
                remove_stock(db, stock_id)

            if investor_id is not None:
                remove_investor(db, investor_id)

            print("CLEANUP: Completed")


if __name__ == "__main__":
    test_trade_service()
