from datetime import datetime, timedelta, timezone
from decimal import Decimal
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.security import create_access_token
from app.core.database import Base, get_db
from app.main import app
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User


def create_customer(session, email):
    user = User(
        name="Customer",
        email=email,
        password_hash="unused-test-password-hash",
        role="customer",
    )
    session.add(user)
    session.commit()
    return user


def customer_headers(user):
    token = create_access_token(str(user.id), user.role)
    return {"Authorization": f"Bearer {token}"}


def create_event(session, *, seats=5, available=None, price="25.00", starts_at=None):
    event = Event(
        title="Theatre Show",
        description=None,
        venue="Main Hall",
        category="Theatre",
        starts_at=starts_at or datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=Decimal(price),
        total_seats=seats,
        available_seats=seats if available is None else available,
    )
    session.add(event)
    session.commit()
    return event


def test_customer_books_multiple_tickets_and_saves_price_snapshot(client_and_session):
    client, session = client_and_session
    customer = create_customer(session, "customer@example.com")
    event = create_event(session, seats=5, price="25.00")
    event_id = event.id

    response = client.post(
        "/bookings",
        json={"event_id": event_id, "quantity": 2},
        headers=customer_headers(customer),
    )

    assert response.status_code == 201
    booking = response.json()
    assert booking["quantity"] == 2
    assert booking["ticket_price"] == "25.00"
    assert booking["total_price"] == "50.00"
    session.expire_all()
    assert session.get(Event, event_id).available_seats == 3


def test_booking_rejects_quantity_above_available_seats(client_and_session):
    client, session = client_and_session
    customer = create_customer(session, "customer@example.com")
    event = create_event(session, seats=2)
    event_id = event.id

    response = client.post(
        "/bookings",
        json={"event_id": event_id, "quantity": 3},
        headers=customer_headers(customer),
    )

    assert response.status_code == 409
    session.expire_all()
    assert session.get(Event, event_id).available_seats == 2
    assert session.scalar(select(Booking).where(Booking.event_id == event_id)) is None


def test_booking_keeps_historical_price_after_event_price_changes(client_and_session):
    client, session = client_and_session
    customer = create_customer(session, "customer@example.com")
    event = create_event(session, price="25.00")
    event_id = event.id

    response = client.post(
        "/bookings",
        json={"event_id": event_id, "quantity": 1},
        headers=customer_headers(customer),
    )
    event = session.get(Event, event_id)
    event.ticket_price = Decimal("40.00")
    session.commit()
    session.expire_all()
    booking = session.scalar(select(Booking).where(Booking.event_id == event_id))

    assert response.status_code == 201
    assert booking.ticket_price == Decimal("25.00")
    assert session.get(Event, event_id).ticket_price == Decimal("40.00")


def test_customer_booking_history_only_contains_their_bookings(client_and_session):
    client, session = client_and_session
    first_customer = create_customer(session, "first@example.com")
    second_customer = create_customer(session, "second@example.com")
    first_event = create_event(session)
    second_event = create_event(session)
    for customer, event in ((first_customer, first_event), (second_customer, second_event)):
        client.post(
            "/bookings",
            json={"event_id": event.id, "quantity": 1},
            headers=customer_headers(customer),
        )

    response = client.get("/bookings", headers=customer_headers(first_customer))

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_id"] == first_event.id


def test_customer_cancels_booking_and_seats_are_restored(client_and_session):
    client, session = client_and_session
    customer = create_customer(session, "customer@example.com")
    event = create_event(session, seats=5)
    event_id = event.id
    booking_response = client.post(
        "/bookings",
        json={"event_id": event_id, "quantity": 2},
        headers=customer_headers(customer),
    )
    booking_id = booking_response.json()["id"]

    response = client.post(
        f"/bookings/{booking_id}/cancel",
        headers=customer_headers(customer),
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    session.expire_all()
    assert session.get(Event, event_id).available_seats == 5


def test_duplicate_cancellation_is_rejected(client_and_session):
    client, session = client_and_session
    customer = create_customer(session, "customer@example.com")
    event = create_event(session)
    booking_response = client.post(
        "/bookings",
        json={"event_id": event.id, "quantity": 1},
        headers=customer_headers(customer),
    )
    booking_id = booking_response.json()["id"]
    cancel_url = f"/bookings/{booking_id}/cancel"

    assert client.post(cancel_url, headers=customer_headers(customer)).status_code == 200
    response = client.post(cancel_url, headers=customer_headers(customer))

    assert response.status_code == 409


def test_customer_cannot_cancel_another_customers_booking(client_and_session):
    client, session = client_and_session
    owner = create_customer(session, "owner@example.com")
    other_customer = create_customer(session, "other@example.com")
    event = create_event(session)
    booking_response = client.post(
        "/bookings",
        json={"event_id": event.id, "quantity": 1},
        headers=customer_headers(owner),
    )

    response = client.post(
        f"/bookings/{booking_response.json()['id']}/cancel",
        headers=customer_headers(other_customer),
    )

    assert response.status_code == 404


def test_started_event_booking_cannot_be_cancelled(client_and_session):
    client, session = client_and_session
    customer = create_customer(session, "customer@example.com")
    event = create_event(session, starts_at=datetime.now(timezone.utc) - timedelta(minutes=1))
    booking_response = client.post(
        "/bookings",
        json={"event_id": event.id, "quantity": 1},
        headers=customer_headers(customer),
    )
    assert booking_response.status_code == 409


@pytest.mark.parametrize("quantity", [0, -1])
def test_booking_rejects_non_positive_quantity(client_and_session, quantity):
    client, session = client_and_session
    customer = create_customer(session, "customer@example.com")
    event = create_event(session)

    response = client.post(
        "/bookings",
        json={"event_id": event.id, "quantity": quantity},
        headers=customer_headers(customer),
    )

    assert response.status_code == 422


def test_concurrent_requests_cannot_book_the_last_seat(tmp_path, monkeypatch):
    monkeypatch.setitem(
        settings.__dict__,
        "JWT_SECRET_KEY",
        "test-secret-that-is-long-enough-for-jwt",
    )
    database_path = tmp_path / "concurrent-bookings.sqlite"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False, "timeout": 30},
    )
    Base.metadata.create_all(engine)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        with test_session() as session:
            yield session

    monkeypatch.setitem(app.dependency_overrides, get_db, override_get_db)
    with test_session() as session:
        customers = [
            create_customer(session, "first@example.com"),
            create_customer(session, "second@example.com"),
        ]
        event = create_event(session, seats=1)
        event_id = event.id
        headers = [customer_headers(customer) for customer in customers]

    def book(headers_for_customer):
        with TestClient(app) as client:
            response = client.post(
                "/bookings",
                json={"event_id": event_id, "quantity": 1},
                headers=headers_for_customer,
            )
            return response.status_code

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            statuses = list(executor.map(book, headers))
        assert sorted(statuses) == [201, 409]
        with test_session() as session:
            assert session.get(Event, event_id).available_seats == 0
            bookings = session.scalars(
                select(Booking).where(Booking.event_id == event_id)
            ).all()
            assert len(bookings) == 1
    finally:
        engine.dispose()
