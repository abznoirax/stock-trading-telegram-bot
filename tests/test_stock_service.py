
from uuid import uuid4

import pytest

from app.database.session import SessionLocal
from app.services.stock_service import (
    register_stock,
    find_stock,
    modify_stock,
    remove_stock,
)


def create_test_data():
    return {
        "companyName": "Apple Inc.",
        "ticker": f"AP{uuid4().hex[:6].upper()}",
        "marketName": "NASDAQ",
        "industryGroup": "Technology",
        "lastTradePrice": 250.50,
        "tradingStatus": "Active",
    }


def test_stock_service():
    with SessionLocal() as db:
        stock_id = None

        try:
            # CREATE
            stock = register_stock(db, create_test_data())
            stock_id = stock.stockID
            print("CREATE: Passed")

            # INVALID CREATE
            invalid_data = create_test_data()
            invalid_data["lastTradePrice"] = -10

            with pytest.raises(ValueError):
                register_stock(db, invalid_data)

            print("INVALID CREATE: Passed")

            # READ
            stock = find_stock(db, stock_id)
            assert stock is not None
            print("READ: Passed")

            # UPDATE
            stock = modify_stock(
                db,
                stock_id,
                {"lastTradePrice": 260.75}
            )

            assert float(stock.lastTradePrice) == 260.75
            print("UPDATE: Passed")

            # INVALID UPDATE
            with pytest.raises(ValueError):
                modify_stock(
                    db,
                    stock_id,
                    {"lastTradePrice": -5}
                )

            stock = find_stock(db, stock_id)
            assert float(stock.lastTradePrice) == 260.75

            print("INVALID UPDATE: Passed")

        finally:
            if stock_id is not None:
                remove_stock(db, stock_id)

            print("CLEANUP: Completed")


if __name__ == "__main__":
    test_stock_service()
