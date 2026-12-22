
from datetime import datetime
from uuid import uuid4

import pytest

from app.database.session import SessionLocal
from app.services.investor_service import register_investor, remove_investor
from app.services.stock_service import register_stock, remove_stock
from app.services.order_service import (
    register_order,
    find_order,
    modify_order,
    remove_order,
)


def test_order_service():
    with SessionLocal() as db:
        investor_id = None
        stock_id = None
        order_number = None

        try:
            # CREATE TEST INVESTOR
            unique_id = str(uuid4().int)[:10]

            investor = register_investor(db, {
                "firstName": "Test",
                "lastName": "Investor",
                "birthDate": None,
                "nationalID": unique_id,
                "mobile": f"09{unique_id[:9]}",
                "email": f"test_{unique_id}@example.com",
                "accountCreationDate": datetime.now(),
                "accountStatus": "Active",
            })

            investor_id = investor.investorID

            # CREATE TEST STOCK
            stock = register_stock(db, {
                "companyName": "Test Company",
                "ticker": f"TS{unique_id[:6]}",
                "marketName": "NASDAQ",
                "industryGroup": "Technology",
                "lastTradePrice": 100.0,
                "tradingStatus": "Active",
            })

            stock_id = stock.stockID

            # CREATE ORDER
            order = register_order(db, {
                "orderType": "Buy",
                "requestedQuantity": 10,
                "offeredPricePerShare": 100.0,
                "orderStatus": "Pending",
                "investorID": investor_id,
                "stockID": stock_id,
            })

            order_number = order.orderNumber
            print("CREATE: Passed")

            # READ
            order = find_order(db, order_number)
            assert order is not None
            print("READ: Passed")

            # UPDATE
            order = modify_order(
                db,
                order_number,
                {"offeredPricePerShare": 105.0}
            )

            assert float(order.offeredPricePerShare) == 105.0
            print("UPDATE: Passed")

            # INVALID ORDER
            with pytest.raises(ValueError):
                register_order(db, {
                    "orderType": "Invalid",
                    "requestedQuantity": -5,
                    "offeredPricePerShare": 100.0,
                    "orderStatus": "Pending",
                    "investorID": investor_id,
                    "stockID": stock_id,
                })

            print("INVALID ORDER: Passed")

        finally:
            if order_number is not None:
                remove_order(db, order_number)

            if stock_id is not None:
                remove_stock(db, stock_id)

            if investor_id is not None:
                remove_investor(db, investor_id)

            print("CLEANUP: Completed")


if __name__ == "__main__":
    test_order_service()
