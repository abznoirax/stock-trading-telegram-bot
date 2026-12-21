
from sqlalchemy import String, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class Stock(Base):
    __tablename__ = "stocks"

    stockID: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    companyName: Mapped[str] = mapped_column(String(150), nullable=False)
    ticker: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    marketName: Mapped[str] = mapped_column(String(100), nullable=False)
    industryGroup: Mapped[str] = mapped_column(String(100), nullable=True)
    lastTradePrice: Mapped[float] = mapped_column(Numeric(18, 4), nullable=True)
    tradingStatus: Mapped[str] = mapped_column(String(30), nullable=False)

    orders = relationship("Order", back_populates="stock")
