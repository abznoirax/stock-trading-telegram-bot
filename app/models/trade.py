
from sqlalchemy import Integer, DateTime, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import date, datetime
from app.database.base import Base


class Trade(Base):
    __tablename__ = "trades"

    tradeID: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tradedQuantity: Mapped[int] = mapped_column(Integer, nullable=False)
    executionPricePerShare: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    tradeDateTime: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    buyOrderNumber: Mapped[int] = mapped_column(
        ForeignKey("orders.orderNumber"), nullable=False
    )

    sellOrderNumber: Mapped[int] = mapped_column(
        ForeignKey("orders.orderNumber"), nullable=False
    )

    buy_order = relationship(
        "Order", back_populates="buy_trades",
        foreign_keys=[buyOrderNumber]
    )

    sell_order = relationship(
        "Order", back_populates="sell_trades",
        foreign_keys=[sellOrderNumber]
    )

    @property
    def totalAmount(self):
        return self.tradedQuantity * self.executionPricePerShare
