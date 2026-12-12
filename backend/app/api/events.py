from datetime import datetime, timezone
from decimal import Decimal
import string
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.auth import get_current_admin, get_current_customer, get_current_user
from app.core.database import get_db
from app.models.event import Event, generate_event_code
from app.models.user import User


router = APIRouter(prefix="/events", tags=["events"])


def validate_event_start(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Event start time must include a timezone")
    if value <= datetime.now(timezone.utc):
        raise ValueError("Event start time must be in the future")
    return value


class EventCreate(BaseModel):
    event_code: str | None = Field(default=None, min_length=1, max_length=20)
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    venue: str = Field(min_length=1, max_length=255)
    category: str = Field(min_length=1, max_length=100)
    starts_at: datetime
    ticket_price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    total_seats: int = Field(gt=0)

    @field_validator("title", "venue", "category")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field must not be blank")
        return value

    @field_validator("description")
    @classmethod
    def strip_description(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None

    @field_validator("event_code")
    @classmethod
    def normalize_event_code(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip().upper()
        if not value or not all(char in string.ascii_uppercase + string.digits + "-" for char in value):
            raise ValueError("Event code may contain only letters, digits, and hyphens")
        return value

    @field_validator("starts_at")
    @classmethod
    def start_must_be_future_and_aware(cls, value: datetime) -> datetime:
        return validate_event_start(value)


class EventUpdate(BaseModel):
    event_code: str | None = Field(default=None, min_length=1, max_length=20)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    venue: str | None = Field(default=None, min_length=1, max_length=255)
    category: str | None = Field(default=None, min_length=1, max_length=100)
    starts_at: datetime | None = None
    ticket_price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=10,
        decimal_places=2,
    )
    total_seats: int | None = Field(default=None, gt=0)

    @field_validator("title", "venue", "category")
    @classmethod
    def strip_required_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("This field must not be blank")
        return value

    @field_validator("description")
    @classmethod
    def strip_description(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None

    @field_validator("event_code")
    @classmethod
    def normalize_event_code(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip().upper()
        if not value or not all(char in string.ascii_uppercase + string.digits + "-" for char in value):
            raise ValueError("Event code may contain only letters, digits, and hyphens")
        return value

    @field_validator("starts_at")
    @classmethod
    def start_must_be_future_and_aware(cls, value: datetime | None) -> datetime | None:
        return validate_event_start(value) if value is not None else None

    @model_validator(mode="after")
    def require_at_least_one_change(self):
        if not self.model_fields_set:
            raise ValueError("Provide at least one field to update")
        return self


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    title: str
    description: str | None
    venue: str
    category: str
    starts_at: datetime
    ticket_price: Decimal
    total_seats: int
    available_seats: int
    created_at: datetime


def _get_event_or_404(session: Session, event_id: int) -> Event:
    event = session.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return event


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event(
    payload: EventCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
) -> Event:
    for attempt in range(3):
        values = payload.model_dump()
        values["event_code"] = values["event_code"] or generate_event_code()
        event = Event(**values, available_seats=payload.total_seats)
        db.add(event)
        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            if payload.event_code or attempt == 2:
                if payload.event_code:
                    raise HTTPException(status_code=409, detail="Event code already exists") from exc
                raise
            continue
        db.refresh(event)
        return event


@router.get("", response_model=list[EventResponse])
@router.get("/search", response_model=list[EventResponse], include_in_schema=True)
def list_events(
    q: str | None = Query(default=None, min_length=1, max_length=200),
    category: str | None = Query(default=None, min_length=1, max_length=100),
    upcoming: bool = True,
    start_from: datetime | None = None,
    start_to: datetime | None = None,
    min_price: Decimal | None = Query(default=None, ge=0, max_digits=10, decimal_places=2),
    max_price: Decimal | None = Query(default=None, ge=0, max_digits=10, decimal_places=2),
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> list[Event]:
    if start_from is not None and (start_from.tzinfo is None or start_from.utcoffset() is None):
        raise HTTPException(status_code=422, detail="start_from must include a timezone")
    if start_to is not None and (start_to.tzinfo is None or start_to.utcoffset() is None):
        raise HTTPException(status_code=422, detail="start_to must include a timezone")
    if start_from is not None and start_to is not None and start_to < start_from:
        raise HTTPException(status_code=422, detail="start_to must be after start_from")
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=422, detail="min_price must be less than or equal to max_price")

    query = select(Event)
    if upcoming:
        query = query.where(Event.starts_at > datetime.now(timezone.utc))
    if q:
        pattern = f"%{q.strip()}%"
        query = query.where(
            or_(
                Event.title.ilike(pattern),
                Event.description.ilike(pattern),
                Event.venue.ilike(pattern),
                Event.category.ilike(pattern),
            )
        )
    if category:
        query = query.where(Event.category.ilike(category.strip()))
    if start_from:
        query = query.where(Event.starts_at >= start_from)
    if start_to:
        query = query.where(Event.starts_at <= start_to)
    if min_price is not None:
        query = query.where(Event.ticket_price >= min_price)
    if max_price is not None:
        query = query.where(Event.ticket_price <= max_price)
    return list(
        db.scalars(
            query.order_by(Event.starts_at.asc(), Event.id.asc())
            .offset(skip)
            .limit(limit)
        )
    )


@router.get("/{event_id}", response_model=EventResponse)
def get_event(
    event_id: int,
    db: Session = Depends(get_db),
    _customer: User = Depends(get_current_customer),
) -> Event:
    return _get_event_or_404(db, event_id)


@router.patch("/{event_id}", response_model=EventResponse)
@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    payload: EventUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
) -> Event:
    event = db.scalar(
        select(Event).where(Event.id == event_id).with_for_update()
    )
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")

    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        if value is None and field != "description":
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null",
            )
    if "event_code" in changes:
        duplicate = db.scalar(
            select(Event.id).where(
                Event.event_code == changes["event_code"], Event.id != event_id
            )
        )
        if duplicate is not None:
            raise HTTPException(status_code=409, detail="Event code already exists")
    if "total_seats" in changes:
        sold_seats = event.total_seats - event.available_seats
        new_total = changes["total_seats"]
        if new_total < sold_seats:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Total seats cannot be lower than seats already booked",
            )
        event.available_seats = new_total - sold_seats
    for field, value in changes.items():
        setattr(event, field, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Event code already exists") from exc
    db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
) -> Response:
    event = _get_event_or_404(db, event_id)
    db.delete(event)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event cannot be deleted while bookings reference it",
        ) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


class AddSeatsRequest(BaseModel):
    seats: int = Field(gt=0, le=2_147_483_647)


@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_event_seats(
    event_id: int,
    payload: AddSeatsRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
) -> Event:
    result = db.execute(
        update(Event)
        .where(
            Event.id == event_id,
            Event.total_seats <= 2_147_483_647 - payload.seats,
        )
        .values(
            total_seats=Event.total_seats + payload.seats,
            available_seats=Event.available_seats + payload.seats,
        )
    )
    if result.rowcount != 1:
        exists = db.get(Event, event_id)
        db.rollback()
        if exists is None:
            raise HTTPException(status_code=404, detail="Event not found")
        raise HTTPException(status_code=409, detail="Event capacity limit exceeded")
    db.commit()
    return _get_event_or_404(db, event_id)
