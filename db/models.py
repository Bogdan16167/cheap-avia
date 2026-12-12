from datetime import date, datetime
from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Route(Base):
    __tablename__ = "routes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    origin: Mapped[str] = mapped_column(String(10), nullable=False)       # Откуда (например, MOW)
    destination: Mapped[str] = mapped_column(String(10), nullable=False)  # Куда (например, AER)
    base_price: Mapped[int | None] = mapped_column(Integer, nullable=True)

    prices: Mapped[list["PriceHistory"]] = relationship(
        back_populates="route", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("origin", "destination", name="uq_route_origin_destination"),
    )


class PriceHistory(Base):
    __tablename__ = "price_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    route_id: Mapped[int] = mapped_column(
        ForeignKey("routes.id", ondelete="CASCADE"), nullable=False
    )
    departure_date: Mapped[date] = mapped_column(Date, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    price: Mapped[int] = mapped_column(Integer, nullable=False)

    route: Mapped["Route"] = relationship(back_populates="prices")

    __table_args__ = (
        Index("ix_price_history_route_departure", "route_id", "departure_date"),
    )