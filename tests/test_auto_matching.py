from uuid import uuid4

from app.database.session import SessionLocal
from app.models.investor import Investor
from app.models.stock import Stock
from app.models.order import Order
from app.models.trade import Trade
from app.services.investor_service import register_investor
from app.services.stock_service import register_stock
from app.services.order_service import register_order


def test_automatic_matching():
    db = SessionLocal()

    unique_id = str(uuid4().int)[:10]

    buyer = None
    seller = None
    stock = None

    try:
        buyer = register_investor(db, {
            "firstName": "Buyer",
            "lastName": "Test",
            "nationalID": unique_id,
            "mobile": "09" + unique_id[:9],
            "email": f"buyer_{unique_id}@test.com",
            "accountStatus": "Active",
        })

        seller_id = str(uuid4().int)[:10]

        seller = register_investor(db, {
            "firstName": "Seller",
            "lastName": "Test",
            "nationalID": seller_id,
            "mobile": "09" + seller_id[:9],
            "email": f"seller_{seller_id}@test.com",
            "accountStatus": "Active",
        })

        stock = register_stock(db, {
            "companyName": "Test Company",
            "ticker": f"T{unique_id[:5]}",
            "marketName": "Test Market",
            "industryGroup": "Technology",
            "lastTradePrice": 100,
            "tradingStatus": "Active",
        })

        buy_order = register_order(db, {
            "orderType": "Buy",
            "requestedQuantity": 10,
            "offeredPricePerShare": 110,
            "investorID": buyer.investorID,
            "stockID": stock.stockID,
        })

        assert buy_order.orderStatus == "Pending"

        sell_order = register_order(db, {
            "orderType": "Sell",
            "requestedQuantity": 10,
            "offeredPricePerShare": 100,
            "investorID": seller.investorID,
            "stockID": stock.stockID,
        })

        db.refresh(buy_order)
        db.refresh(sell_order)

        trades = (
            db.query(Trade)
            .filter(
                Trade.buyOrderNumber == buy_order.orderNumber,
                Trade.sellOrderNumber == sell_order.orderNumber,
            )
            .all()
        )

        assert len(trades) == 1
        assert trades[0].tradedQuantity == 10

        assert buy_order.orderStatus == "Filled"
        assert sell_order.orderStatus == "Filled"

        print("AUTOMATIC MATCHING: Passed")
        print("TRADE CREATION: Passed")
        print("ORDER STATUS UPDATE: Passed")

    finally:
        # Remove dependent records first
        if buy_order if "buy_order" in locals() else False:
            db.query(Trade).filter(
                Trade.buyOrderNumber == buy_order.orderNumber
            ).delete(synchronize_session=False)

        if sell_order if "sell_order" in locals() else False:
            db.query(Trade).filter(
                Trade.sellOrderNumber == sell_order.orderNumber
            ).delete(synchronize_session=False)

        db.flush()

        if "buy_order" in locals():
            db.delete(buy_order)

        if "sell_order" in locals():
            db.delete(sell_order)

        if stock:
            db.delete(stock)

        if buyer:
            db.delete(buyer)

        if seller:
            db.delete(seller)

        db.commit()
        db.close()


if __name__ == "__main__":
    test_automatic_matching()