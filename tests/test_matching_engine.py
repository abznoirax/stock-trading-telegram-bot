
from datetime import datetime
from uuid import uuid4

from app.database.session import SessionLocal
from app.services.investor_service import register_investor, remove_investor
from app.services.stock_service import register_stock, remove_stock
from app.services.order_service import register_order, remove_order
from app.repositories.trade_repository import (
    get_trades_by_order,
    delete_trade,
)


def create_investor(db, name):
    unique_id = str(uuid4().int)[:10]

    return register_investor(db, {
        "firstName": name,
        "lastName": "Test",
        "birthDate": None,
        "nationalID": unique_id,
        "mobile": "09" + unique_id[:9],
        "email": f"{name.lower()}_{unique_id}@example.com",
        "accountCreationDate": datetime.now(),
        "accountStatus": "Active",
    })


def test_matching_engine():
    with SessionLocal() as db:
        buyer_id = None
        seller_id = None
        stock_id = None
        buy_order_id = None
        sell_order_ids = []
        all_trades = []

        try:
            # 1. CREATE BUYER AND SELLER
            buyer = create_investor(db, "Buyer")
            seller = create_investor(db, "Seller")

            buyer_id = buyer.investorID
            seller_id = seller.investorID

            # 2. CREATE STOCK
            stock = register_stock(db, {
                "companyName": "Matching Test Company",
                "ticker": f"M{uuid4().hex[:5].upper()}",
                "marketName": "NASDAQ",
                "industryGroup": "Technology",
                "lastTradePrice": 100.0,
                "tradingStatus": "Active",
            })

            stock_id = stock.stockID

            # 3. CREATE BUY ORDER
            buy_order = register_order(db, {
                "orderType": "Buy",
                "requestedQuantity": 10,
                "offeredPricePerShare": 110.0,
                "investorID": buyer_id,
                "stockID": stock_id,
            })

            buy_order_id = buy_order.orderNumber

            assert buy_order.orderStatus == "Pending"

            print("BUY ORDER: Passed")

            # 4. CREATE FIRST SELL ORDER
            # Automatically matches 6 shares with the buy order.
            sell_order_1 = register_order(db, {
                "orderType": "Sell",
                "requestedQuantity": 6,
                "offeredPricePerShare": 100.0,
                "investorID": seller_id,
                "stockID": stock_id,
            })

            sell_order_ids.append(sell_order_1.orderNumber)

            first_trades = get_trades_by_order(db, buy_order_id)

            assert len(first_trades) == 1
            assert first_trades[0].tradedQuantity == 6

            print("FIRST AUTOMATIC MATCH: Passed")

            # 5. CREATE SECOND SELL ORDER
            # Automatically matches the remaining 4 shares.
            sell_order_2 = register_order(db, {
                "orderType": "Sell",
                "requestedQuantity": 4,
                "offeredPricePerShare": 105.0,
                "investorID": seller_id,
                "stockID": stock_id,
            })

            sell_order_ids.append(sell_order_2.orderNumber)

            # 6. VERIFY ALL TRADES
            all_trades = get_trades_by_order(db, buy_order_id)

            assert len(all_trades) == 2
            assert sum(t.tradedQuantity for t in all_trades) == 10

            print("MATCHING: Passed")
            print("TOTAL TRADED QUANTITY: Passed")

            # 7. VERIFY ORDER STATUSES
            db.refresh(buy_order)
            db.refresh(sell_order_1)
            db.refresh(sell_order_2)

            assert buy_order.orderStatus == "Filled"
            assert sell_order_1.orderStatus == "Filled"
            assert sell_order_2.orderStatus == "Filled"

            print("ORDER STATUS: Passed")

            # 8. VERIFY EXECUTION PRICES
            assert all(
                float(trade.executionPricePerShare) == 110.0
                for trade in all_trades
            )

            print("EXECUTION PRICE: Passed")

            # 9. VERIFY TRADE RECORDS
            first_order_trades = get_trades_by_order(
                db, sell_order_ids[0]
            )
            second_order_trades = get_trades_by_order(
                db, sell_order_ids[1]
            )

            assert len(first_order_trades) == 1
            assert len(second_order_trades) == 1

            print("TRADE RECORDS: Passed")

        finally:
            # 10. CLEANUP
            if buy_order_id is not None:
                trades = get_trades_by_order(db, buy_order_id)

                for trade in trades:
                    delete_trade(db, trade.tradeID)

            for order_id in sell_order_ids:
                remove_order(db, order_id)

            if buy_order_id is not None:
                remove_order(db, buy_order_id)

            if stock_id is not None:
                remove_stock(db, stock_id)

            if buyer_id is not None:
                remove_investor(db, buyer_id)

            if seller_id is not None:
                remove_investor(db, seller_id)

            print("CLEANUP: Completed")


if __name__ == "__main__":
    test_matching_engine()
