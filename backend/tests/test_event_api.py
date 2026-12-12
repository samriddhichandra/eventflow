from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.core.security import create_access_token
from app.models.event import Event
from app.models.user import User


def create_user(session, role, email):
    user = User(
        name=role.title(),
        email=email,
        password_hash="unused-test-password-hash",
        role=role,
    )
    session.add(user)
    session.commit()
    return user


def auth_headers(user):
    token = create_access_token(str(user.id), user.role)
    return {"Authorization": f"Bearer {token}"}


def event_payload(**updates):
    payload = {
        "title": "Evening Jazz",
        "description": "A live jazz performance",
        "venue": "Blue Note Hall",
        "category": "Music",
        "starts_at": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": "35.50",
        "total_seats": 80,
    }
    payload.update(updates)
    return payload


def test_admin_can_create_event(client_and_session):
    client, session = client_and_session
    admin = create_user(session, "admin", "admin@example.com")

    response = client.post(
        "/events",
        json=event_payload(),
        headers=auth_headers(admin),
    )

    assert response.status_code == 201
    event = response.json()
    assert event["title"] == "Evening Jazz"
    assert event["ticket_price"] == "35.50"
    assert event["total_seats"] == 80
    assert event["available_seats"] == 80
    assert event["event_code"]
    assert session.scalar(select(Event).where(Event.id == event["id"]))


def test_customer_cannot_create_event(client_and_session):
    client, session = client_and_session
    customer = create_user(session, "customer", "customer@example.com")

    response = client.post(
        "/events",
        json=event_payload(),
        headers=auth_headers(customer),
    )

    assert response.status_code == 403


def test_customer_can_browse_upcoming_events_and_search(client_and_session):
    client, session = client_and_session
    customer = create_user(session, "customer", "customer@example.com")
    future = datetime.now(timezone.utc) + timedelta(days=30)
    session.add_all(
        [
            Event(
                title="Evening Jazz",
                description="Smooth jazz",
                venue="Blue Note Hall",
                category="Music",
                starts_at=future,
                ticket_price=Decimal("35.50"),
                total_seats=80,
                available_seats=80,
            ),
            Event(
                title="Comedy Night",
                description="Stand-up comedy",
                venue="Laugh House",
                category="Comedy",
                starts_at=future,
                ticket_price=Decimal("20.00"),
                total_seats=60,
                available_seats=60,
            ),
            Event(
                title="Past Jazz",
                description="Past show",
                venue="Old Hall",
                category="Music",
                starts_at=datetime.now(timezone.utc) - timedelta(days=1),
                ticket_price=Decimal("10.00"),
                total_seats=20,
                available_seats=20,
            ),
        ]
    )
    session.commit()

    response = client.get("/events?q=jazz&category=Music", headers=auth_headers(customer))

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Evening Jazz"]


def test_event_price_filters_apply_in_database_and_search_alias_works(client_and_session):
    client, session = client_and_session
    customer = create_user(session, "customer", "price-filter@example.com")
    future = datetime.now(timezone.utc) + timedelta(days=30)
    session.add_all([
        Event(title="Low", description=None, venue="Hall", category="Music", starts_at=future,
              ticket_price=Decimal("10.00"), total_seats=5, available_seats=5),
        Event(title="Mid", description=None, venue="Hall", category="Music", starts_at=future,
              ticket_price=Decimal("20.00"), total_seats=5, available_seats=5),
        Event(title="High", description=None, venue="Hall", category="Music", starts_at=future,
              ticket_price=Decimal("30.00"), total_seats=5, available_seats=5),
    ])
    session.commit()

    minimum = client.get("/events?min_price=20", headers=auth_headers(customer))
    maximum = client.get("/events/search?max_price=20", headers=auth_headers(customer))
    bounded = client.get("/events/search?min_price=20&max_price=20", headers=auth_headers(customer))

    assert [event["title"] for event in minimum.json()] == ["Mid", "High"]
    assert [event["title"] for event in maximum.json()] == ["Low", "Mid"]
    assert [event["title"] for event in bounded.json()] == ["Mid"]


def test_event_price_filters_reject_invalid_ranges(client_and_session):
    client, session = client_and_session
    customer = create_user(session, "customer", "invalid-price@example.com")

    response = client.get("/events?min_price=30&max_price=20", headers=auth_headers(customer))

    assert response.status_code == 422


def test_event_code_is_unique_and_cannot_be_changed_to_duplicate(client_and_session):
    client, session = client_and_session
    admin = create_user(session, "admin", "codes@example.com")
    first = client.post("/events", json=event_payload(), headers=auth_headers(admin))
    second = client.post("/events", json=event_payload(title="Second event"), headers=auth_headers(admin))

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["event_code"] != second.json()["event_code"]
    duplicate_create = client.post(
        "/events",
        json=event_payload(title="Duplicate code", event_code=first.json()["event_code"]),
        headers=auth_headers(admin),
    )
    assert duplicate_create.status_code == 409
    duplicate = client.put(
        f"/events/{second.json()['id']}",
        json={"event_code": first.json()["event_code"]},
        headers=auth_headers(admin),
    )
    assert duplicate.status_code == 409


def test_compatibility_routes_support_put_and_booking_aliases(client_and_session):
    client, session = client_and_session
    admin = create_user(session, "admin", "compat-admin@example.com")
    customer = create_user(session, "customer", "compat-customer@example.com")
    created = client.post("/events", json=event_payload(), headers=auth_headers(admin))
    event_id = created.json()["id"]

    updated = client.put(f"/api/events/{event_id}", json={"title": "Updated"}, headers=auth_headers(admin))
    booking = client.post(f"/api/events/{event_id}/book", json={"tickets": 2}, headers=auth_headers(customer))
    history = client.get("/api/bookings/me", headers=auth_headers(customer))

    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated"
    assert booking.status_code == 201
    assert booking.json()["quantity"] == 2
    assert len(history.json()) == 1
    assert client.delete(f"/api/events/{event_id}", headers=auth_headers(customer)).status_code == 403


def test_admin_add_seats_route_is_atomic_validated_and_admin_only(client_and_session):
    client, session = client_and_session
    admin = create_user(session, "admin", "seat-admin@example.com")
    customer = create_user(session, "customer", "seat-customer@example.com")
    created = client.post("/events", json=event_payload(total_seats=10), headers=auth_headers(admin))
    event_id = created.json()["id"]
    booked = client.post("/events", json=event_payload(title="Other"), headers=auth_headers(admin))
    booked_id = booked.json()["id"]
    client.post(f"/events/{booked_id}/book", json={"tickets": 3}, headers=auth_headers(customer))

    added = client.post(f"/events/{booked_id}/add-seats", json={"seats": 7}, headers=auth_headers(admin))
    assert added.status_code == 200
    assert added.json()["total_seats"] == 87
    assert added.json()["available_seats"] == 84
    api_added = client.post(f"/api/events/{event_id}/add-seats", json={"seats": 2}, headers=auth_headers(admin))
    assert api_added.status_code == 200
    assert api_added.json()["total_seats"] == 12
    assert api_added.json()["available_seats"] == 12
    assert client.post(f"/events/{event_id}/add-seats", json={"seats": 0}, headers=auth_headers(admin)).status_code == 422
    assert client.post(f"/events/{event_id}/add-seats", json={"seats": 1}, headers=auth_headers(customer)).status_code == 403


def test_admin_can_list_past_events_for_catalog_management(client_and_session):
    client, session = client_and_session
    admin = create_user(session, "admin", "admin@example.com")
    session.add(
        Event(
            title="Past Jazz",
            description=None,
            venue="Old Hall",
            category="Music",
            starts_at=datetime.now(timezone.utc) - timedelta(days=1),
            ticket_price=Decimal("10.00"),
            total_seats=20,
            available_seats=10,
        )
    )
    session.commit()

    response = client.get("/events?upcoming=false", headers=auth_headers(admin))

    assert response.status_code == 200
    assert response.json()[0]["title"] == "Past Jazz"


def test_event_api_allows_frontend_cors_preflight(client_and_session):
    client, _ = client_and_session

    response = client.options(
        "/events",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_customer_can_get_event_details_and_unknown_id_is_404(client_and_session):
    client, session = client_and_session
    customer = create_user(session, "customer", "customer@example.com")
    starts_at = datetime.now(timezone.utc) + timedelta(days=30)
    event = Event(
        **{
            **event_payload(),
            "starts_at": starts_at,
            "ticket_price": Decimal("35.50"),
            "available_seats": 80,
        }
    )
    session.add(event)
    session.commit()

    response = client.get(f"/events/{event.id}", headers=auth_headers(customer))
    unknown_response = client.get("/events/999999", headers=auth_headers(customer))

    assert response.status_code == 200
    assert response.json()["id"] == event.id
    assert unknown_response.status_code == 404


def test_admin_can_update_and_delete_event(client_and_session):
    client, session = client_and_session
    admin = create_user(session, "admin", "admin@example.com")
    event = Event(
        title="Evening Jazz",
        description=None,
        venue="Blue Note Hall",
        category="Music",
        starts_at=datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=Decimal("35.50"),
        total_seats=80,
        available_seats=80,
    )
    session.add(event)
    session.commit()
    event_id = event.id

    update_response = client.patch(
        f"/events/{event_id}",
        json={"title": "Jazz Festival", "total_seats": 100},
        headers=auth_headers(admin),
    )
    delete_response = client.delete(
        f"/events/{event_id}",
        headers=auth_headers(admin),
    )

    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Jazz Festival"
    assert update_response.json()["available_seats"] == 100
    assert delete_response.status_code == 204
    session.expire_all()
    assert session.get(Event, event_id) is None


def test_customer_cannot_update_or_delete_event(client_and_session):
    client, session = client_and_session
    customer = create_user(session, "customer", "customer@example.com")
    event = Event(
        title="Evening Jazz",
        description=None,
        venue="Blue Note Hall",
        category="Music",
        starts_at=datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=Decimal("35.50"),
        total_seats=80,
        available_seats=80,
    )
    session.add(event)
    session.commit()
    headers = auth_headers(customer)

    update_response = client.patch(
        f"/events/{event.id}", json={"title": "Changed"}, headers=headers
    )
    delete_response = client.delete(f"/events/{event.id}", headers=headers)

    assert update_response.status_code == 403
    assert delete_response.status_code == 403


@pytest.mark.parametrize(
    "changes",
    [
        {"ticket_price": "-1.00"},
        {"starts_at": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()},
        {"starts_at": "2035-06-01T12:00:00"},
        {"total_seats": 0},
    ],
)
def test_create_rejects_invalid_event_values(client_and_session, changes):
    client, session = client_and_session
    admin = create_user(session, "admin", "admin@example.com")

    response = client.post(
        "/events",
        json=event_payload(**changes),
        headers=auth_headers(admin),
    )

    assert response.status_code == 422
