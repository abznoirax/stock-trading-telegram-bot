
from sqlalchemy.orm import Session

from app.repositories import stock_repository
from app.utils.validators import validate_stock


def register_stock(db: Session, stock_data: dict):
    errors = validate_stock(stock_data)

    if errors:
        raise ValueError("; ".join(errors))

    return stock_repository.create_stock(db, stock_data)


def find_stock(db: Session, stock_id: int):
    return stock_repository.get_stock(db, stock_id)


def list_stocks(db: Session):
    return stock_repository.get_all_stocks(db)


def modify_stock(db: Session, stock_id: int, update_data: dict):
    stock = stock_repository.get_stock(db, stock_id)

    if stock is None:
        return None

    current_data = {
        "companyName": stock.companyName,
        "ticker": stock.ticker,
        "marketName": stock.marketName,
        "industryGroup": stock.industryGroup,
        "lastTradePrice": stock.lastTradePrice,
        "tradingStatus": stock.tradingStatus,
    }

    current_data.update(update_data)

    errors = validate_stock(current_data)

    if errors:
        raise ValueError("; ".join(errors))

    return stock_repository.update_stock(db, stock_id, update_data)


def remove_stock(db: Session, stock_id: int):
    return stock_repository.delete_stock(db, stock_id)
