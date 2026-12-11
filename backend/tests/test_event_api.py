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
