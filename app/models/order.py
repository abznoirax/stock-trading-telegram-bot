
from sqlalchemy import String, DateTime, Numeric, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import date, datetime
from app.database.base import Base


class Order(Base):
    __tablename__ = "orders"

    orderNumber: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    orderType: Mapped[str] = mapped_column(String(20), nullable=False)
    requestedQuantity: Mapped[int] = mapped_column(Integer, nullable=False)
    offeredPricePerShare: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    orderDateTime: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    orderStatus: Mapped[str] = mapped_column(String(30), nullable=False)

    investorID: Mapped[int] = mapped_column(
        ForeignKey("investors.investorID"), nullable=False
    )

    stockID: Mapped[int] = mapped_column(
        ForeignKey("stocks.stockID"), nullable=False
    )

    investor = relationship("Investor", back_populates="orders")
    stock = relationship("Stock", back_populates="orders")

    buy_trades = relationship(
        "Trade", back_populates="buy_order",
        foreign_keys="Trade.buyOrderNumber"
    )

    sell_trades = relationship(
        "Trade", back_populates="sell_order",
        foreign_keys="Trade.sellOrderNumber"
    )
