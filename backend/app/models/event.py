from datetime import datetime
from decimal import Decimal
import secrets

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def generate_event_code() -> str:
    return f"EVT-{secrets.token_hex(5).upper()}"


class Event(Base):
    __tablename__ = "events"

    bookings = relationship("Booking", back_populates="event")

    __table_args__ = (
        CheckConstraint(
            "total_seats >= 0",
            name="ck_events_total_seats_non_negative",
        ),
        CheckConstraint(
            "available_seats >= 0",
            name="ck_events_available_seats_non_negative",
        ),
        CheckConstraint(
            "available_seats <= total_seats",
            name="ck_events_available_not_exceed_total",
        ),
        CheckConstraint(
            "ticket_price >= 0",
            name="ck_events_ticket_price_non_negative",
        ),
        UniqueConstraint("event_code", name="uq_events_event_code"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    event_code: Mapped[str] = mapped_column(
        String(20), nullable=False,
        default=generate_event_code,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    venue: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    category: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    starts_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    ticket_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    total_seats: Mapped[int] = mapped_column(
        nullable=False,
    )

    available_seats: Mapped[int] = mapped_column(
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
