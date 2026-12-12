from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, computed_field
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.api.auth import get_current_customer
from app.core.database import get_db
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User


router = APIRouter(prefix="/bookings", tags=["bookings"])
compat_router = APIRouter(tags=["bookings"])


class BookingCreate(BaseModel):
    event_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=10_000)


class AssessmentBookingCreate(BaseModel):
    tickets: int = Field(gt=0, le=10_000)


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_id: int
    quantity: int
    ticket_price: Decimal
    status: str
    created_at: datetime

    @computed_field
    @property
    def total_price(self) -> Decimal:
        return self.ticket_price * self.quantity


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    customer: User = Depends(get_current_customer),
) -> Booking:
    now = datetime.now(timezone.utc)
    reservation = db.execute(
        update(Event)
        .where(
            Event.id == payload.event_id,
            Event.available_seats >= payload.quantity,
            Event.starts_at > now,
        )
        .values(available_seats=Event.available_seats - payload.quantity)
    )

    if reservation.rowcount != 1:
        event = db.get(Event, payload.event_id)
        event_start = event.starts_at if event is not None else None
        if event_start is not None and (
            event_start.tzinfo is None or event_start.utcoffset() is None
        ):
            event_start = event_start.replace(tzinfo=timezone.utc)
        db.rollback()
        if event is None:
            raise HTTPException(status_code=404, detail="Event not found")
        if event_start is not None and event_start <= now:
            raise HTTPException(status_code=409, detail="Bookings are closed for this event")
        raise HTTPException(status_code=409, detail="Not enough seats available")

    event = db.get(Event, payload.event_id)
    booking = Booking(
        user_id=customer.id,
        event_id=event.id,
        quantity=payload.quantity,
        ticket_price=event.ticket_price,
    )
    db.add(booking)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(booking)
    return booking


@compat_router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event_compat(
    event_id: int,
    payload: AssessmentBookingCreate,
    db: Session = Depends(get_db),
    customer: User = Depends(get_current_customer),
) -> Booking:
    return create_booking(
        BookingCreate(event_id=event_id, quantity=payload.tickets), db, customer
    )


@router.get("", response_model=list[BookingResponse])
@router.get("/me", response_model=list[BookingResponse])
def list_bookings(
    db: Session = Depends(get_db),
    customer: User = Depends(get_current_customer),
) -> list[Booking]:
    return list(
        db.scalars(
            select(Booking)
            .where(Booking.user_id == customer.id)
            .order_by(Booking.created_at.desc(), Booking.id.desc())
        )
    )


@router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse,
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    customer: User = Depends(get_current_customer),
) -> Booking:
    booking = db.scalar(
        select(Booking)
        .where(
            Booking.id == booking_id,
            Booking.user_id == customer.id,
        )
        .with_for_update()
    )
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status != "confirmed":
        raise HTTPException(status_code=409, detail="Booking is already cancelled")

    event = db.get(Event, booking.event_id)
    event_start = event.starts_at
    if event_start.tzinfo is None or event_start.utcoffset() is None:
        event_start = event_start.replace(tzinfo=timezone.utc)
    if event_start <= datetime.now(timezone.utc):
        raise HTTPException(status_code=409, detail="This booking is no longer eligible for cancellation")

    restoration = db.execute(
        update(Event)
        .where(
            Event.id == event.id,
            Event.available_seats + booking.quantity <= Event.total_seats,
        )
        .values(available_seats=Event.available_seats + booking.quantity)
    )
    if restoration.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=409, detail="Event inventory cannot be restored safely")

    booking.status = "cancelled"
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(booking)
    return booking
