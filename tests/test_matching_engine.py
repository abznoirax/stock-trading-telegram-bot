
from datetime import datetime
from uuid import uuid4

from app.database.session import SessionLocal
from app.services.investor_service import register_investor, remove_investor
from app.services.stock_service import register_stock, remove_stock
from app.services.order_service import register_order, remove_order
from app.services.matching_engine import match_order
from app.repositories.trade_repository import (
    get_trades_by_order,
    delete_trade,
)


def create_investor(db, name):
    unique_id = str(uuid4().int)[:10]

    investor = register_investor(db, {
        "firstName": name,
        "lastName": "Test",
        "birthDate": None,
        "nationalID": unique_id,
        "mobile": "09" + unique_id[:9],
        "email": f"{name.lower()}_{unique_id}@example.com",
        "accountCreationDate": datetime.now(),
        "accountStatus": "Active",
    })

    return investor


def test_matching_engine():
    with SessionLocal() as db:
        buyer_id = None
        seller_id = None
        stock_id = None
        buy_order_id = None
        sell_order_ids = []

        try:
            # CREATE BUYER AND SELLER
            buyer = create_investor(db, "Buyer")
            seller = create_investor(db, "Seller")

            buyer_id = buyer.investorID
            seller_id = seller.investorID

            # CREATE STOCK
            stock = register_stock(db, {
                "companyName": "Matching Test Company",
                "ticker": f"M{uuid4().hex[:5].upper()}",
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
                "offeredPricePerShare": 110.0,
                "orderStatus": "Pending",
                "investorID": buyer_id,
                "stockID": stock_id,
            })

            buy_order_id = buy_order.orderNumber

            # CREATE FIRST SELL ORDER
            sell_order_1 = register_order(db, {
                "orderType": "Sell",
                "requestedQuantity": 6,
                "offeredPricePerShare": 100.0,
                "orderStatus": "Pending",
                "investorID": seller_id,
                "stockID": stock_id,
            })

            sell_order_ids.append(sell_order_1.orderNumber)

            # CREATE SECOND SELL ORDER
            sell_order_2 = register_order(db, {
                "orderType": "Sell",
                "requestedQuantity": 4,
                "offeredPricePerShare": 105.0,
                "orderStatus": "Pending",
                "investorID": seller_id,
                "stockID": stock_id,
            })

            sell_order_ids.append(sell_order_2.orderNumber)

            # RUN MATCHING ENGINE
            trades = match_order(db, buy_order_id)

            assert len(trades) == 2
            assert sum(t.tradedQuantity for t in trades) == 10

            print("MATCHING: Passed")

            # CHECK ORDER STATUSES
            db.refresh(buy_order)
            db.refresh(sell_order_1)
            db.refresh(sell_order_2)

            assert buy_order.orderStatus == "Filled"
            assert sell_order_1.orderStatus == "Filled"
            assert sell_order_2.orderStatus == "Filled"

            print("ORDER STATUS: Passed")

            # CHECK EXECUTION PRICES
            assert all(
                float(trade.executionPricePerShare) == 110.0
                for trade in trades
            )

            print("EXECUTION PRICE: Passed")

            # CHECK TRADE RECORDS
            saved_trades = get_trades_by_order(db, buy_order_id)
            assert len(saved_trades) == 2

            print("TRADE RECORDS: Passed")

        finally:
            # DELETE TRADES FIRST
            if buy_order_id is not None:
                trades = get_trades_by_order(db, buy_order_id)

                for trade in trades:
                    delete_trade(db, trade.tradeID)

            # DELETE ORDERS
            if buy_order_id is not None:
                remove_order(db, buy_order_id)

            for order_id in sell_order_ids:
                remove_order(db, order_id)

            # DELETE STOCK AND INVESTORS
            if stock_id is not None:
                remove_stock(db, stock_id)

            if buyer_id is not None:
                remove_investor(db, buyer_id)

            if seller_id is not None:
                remove_investor(db, seller_id)

            print("CLEANUP: Completed")


if __name__ == "__main__":
    test_matching_engine()
