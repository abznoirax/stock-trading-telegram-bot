from sqlalchemy import String, Date, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import date, datetime
from app.database.base import Base

class Investor(Base):
    __tablename__ = "investors"

    investorID: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    firstName: Mapped[str] = mapped_column(String(100), nullable=False)
    lastName: Mapped[str] = mapped_column(String(100), nullable=False)
    birthDate: Mapped[date] = mapped_column(Date, nullable=True)
    nationalID: Mapped[str] = mapped_column(String(20), unique=True, nullable=True)
    mobile: Mapped[str] = mapped_column(String(20), unique=True, nullable=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    accountCreationDate: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    accountStatus: Mapped[str] = mapped_column(String(30), nullable=False)

    orders = relationship("Order", back_populates="investor")