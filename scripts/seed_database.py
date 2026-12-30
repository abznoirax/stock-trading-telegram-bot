"""Delete all data and fill the database with fake data.

Run from the project root:
    uv run python -m script.seed_database
"""
import random
from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import func, select, text

from app.database.connection import engine
from app.database.session import SessionLocal
from app.models.investor import Investor
from app.models.order import Order
from app.models.stock import Stock
from app.models.trade import Trade
from app.services.matching_engine import match_order


INVESTOR_COUNT = 10
ORDER_COUNT = 40

FIRST_NAMES = ["Ali", "Sara", "Reza", "Maryam", "Hossein",
               "Zahra", "Amir", "Neda", "Mehdi", "Leila"]
LAST_NAMES = ["Ahmadi", "Karimi", "Rahimi", "Hosseini", "Moradi",
              "Jafari", "Kazemi", "Sadeghi", "Ebrahimi", "Akbari"]

# (company, ticker, market, industry, base price, status)
STOCKS = [
    ("Apple", "AAPL", "NASDAQ", "Technology", 200, "Active"),
    ("Microsoft", "MSFT", "NASDAQ", "Technology", 400, "Active"),
    ("Tesla", "TSLA", "NASDAQ", "Automotive", 250, "Active"),
    ("Coca Cola", "KO", "NYSE", "Beverages", 60, "Active"),
    ("Pfizer", "PFE", "NYSE", "Healthcare", 30, "Suspended"),
]


def confirm() -> bool:
    print("WARNING: all investors, stocks, orders and trades will be DELETED.")
    print(f"Host:     {engine.url.host}")
    print(f"Database: {engine.url.database}")
    answer = input("Type the database name to continue: ").strip()
    return answer == engine.url.database


def clear_tables(db):
    # Keeps the table structure and alembic_version; resets IDs to 1.
    db.execute(text(
        "TRUNCATE TABLE trades, orders, stocks, investors "
        "RESTART IDENTITY CASCADE"
    ))


def create_investors(db):
    investors = []

    for i in range(INVESTOR_COUNT):
        first = FIRST_NAMES[i % len(FIRST_NAMES)]
        last = LAST_NAMES[i % len(LAST_NAMES)]

        investors.append(Investor(
            firstName=first,
            lastName=last,
            birthDate=date(random.randint(1970, 2003),
                           random.randint(1, 12),
                           random.randint(1, 28)),
            nationalID=f"{1000000000 + i}",
            mobile=f"0912{i:07d}",
            email=f"{first.lower()}.{last.lower()}{i}@example.com",
            accountCreationDate=datetime.now() - timedelta(days=60 + i),
            # The last investor is inactive, to test that case in the bot.
            accountStatus="Inactive" if i == INVESTOR_COUNT - 1 else "Active",
        ))

    db.add_all(investors)
    db.flush()
    return investors


def create_stocks(db):
    stocks = [
        Stock(
            companyName=company,
            ticker=ticker,
            marketName=market,
            industryGroup=industry,
            lastTradePrice=Decimal(price),
            tradingStatus=status,
        )
        for company, ticker, market, industry, price, status in STOCKS
    ]

    db.add_all(stocks)
    db.flush()
    return stocks


def create_orders(db, investors, stocks):
    active_investors = [i for i in investors if i.accountStatus == "Active"]
    active_stocks = [s for s in stocks if s.tradingStatus == "Active"]
    base_prices = {ticker: price for _, ticker, _, _, price, _ in STOCKS}
    start = datetime.now() - timedelta(days=7)

    for i in range(ORDER_COUNT):
        stock = random.choice(active_stocks)
        factor = Decimal(random.randint(97, 103)) / Decimal(100)

        order = Order(
            orderType=random.choice(["Buy", "Sell"]),
            requestedQuantity=random.randint(1, 20) * 5,
            offeredPricePerShare=base_prices[stock.ticker] * factor,
            orderDateTime=start + timedelta(hours=i * 3),
            orderStatus="Pending",
            investorID=random.choice(active_investors).investorID,
            stockID=stock.stockID,
        )
        db.add(order)
        db.flush()

        # Use the real matching engine, so trades and statuses stay consistent.
        trades = match_order(db, order.orderNumber)

        if trades:
            stock.lastTradePrice = trades[-1].executionPricePerShare
            db.flush()


def main():
    if not confirm():
        print("Cancelled. Nothing was changed.")
        return

    random.seed(42)

    # One transaction: if anything fails, the old data is kept.
    with SessionLocal() as db, db.begin():
        clear_tables(db)
        investors = create_investors(db)
        stocks = create_stocks(db)
        create_orders(db, investors, stocks)

    with SessionLocal() as db:
        for model in (Investor, Stock, Order, Trade):
            count = db.scalar(select(func.count()).select_from(model))
            print(f"{model.__tablename__}: {count}")

    print("Done.")


if __name__ == "__main__":
    main()