"""Run isolated EventFlow API journeys against a temporary local PostgreSQL schema.

The script refuses non-local hosts, creates a uniquely named schema, routes all
test connections to it, and drops only that schema in a finally block. It does
not read or write the public schema or existing user/event/booking rows.
"""

from __future__ import annotations

import os
import secrets
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import settings
from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User


LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
TEST_SCHEMA_PREFIX = "eventflow_it_"


def _auth_headers(client: TestClient, email: str, password: str) -> dict[str, str]:
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def _insert_event(session, *, title: str, seats: int = 5, starts_at=None) -> Event:
    event = Event(
        title=title,
        description="PostgreSQL integration test event.",
        venue="Disposable Test Hall, Bengaluru",
        category="Integration Test",
        starts_at=starts_at or datetime.now(timezone.utc) + timedelta(days=45),
        ticket_price=Decimal("499.00"),
        total_seats=seats,
        available_seats=seats,
    )
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


def run() -> None:
    raw_url = os.environ.get("EVENTFLOW_TEST_DATABASE_URL")
    if not raw_url:
        raise SystemExit(
            "Set EVENTFLOW_TEST_DATABASE_URL to a local disposable PostgreSQL database URL first."
        )

    database_url = make_url(raw_url)
    if database_url.get_backend_name() != "postgresql" or database_url.host not in LOCAL_HOSTS:
        raise SystemExit("Refusing to run: this script only accepts a local PostgreSQL host.")

    schema = f"{TEST_SCHEMA_PREFIX}{secrets.token_hex(6)}"
    if not schema.startswith(TEST_SCHEMA_PREFIX) or not schema.replace("_", "").isalnum():
        raise SystemExit("Refusing to use an unexpected temporary schema name.")

    control_engine = create_engine(database_url, pool_pre_ping=True)
    test_url: URL = database_url.set(
        query={**database_url.query, "options": f"-csearch_path={schema}"}
    )
    test_engine = None
    old_jwt_secret = settings.JWT_SECRET_KEY
    settings.JWT_SECRET_KEY = secrets.token_urlsafe(48)

    try:
        with control_engine.begin() as connection:
            connection.execute(text(f'CREATE SCHEMA "{schema}"'))

        test_engine = create_engine(test_url, pool_pre_ping=True)
        Base.metadata.create_all(test_engine)
        TestSession = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)

        def override_get_db():
            with TestSession() as session:
                yield session

        app.dependency_overrides[get_db] = override_get_db

        admin_email = "postgres-admin@eventflow-integration.test"
        admin_password = secrets.token_urlsafe(20)
        other_email = "other-customer@eventflow-integration.test"
        with TestSession() as session:
            session.add_all(
                [
                    User(
                        name="Integration Admin",
                        email=admin_email,
                        password_hash=hash_password(admin_password),
                        role="admin",
                    ),
                    User(
                        name="Other Customer",
                        email=other_email,
                        password_hash=hash_password(secrets.token_urlsafe(20)),
                        role="customer",
                    ),
                ]
            )
            session.commit()
            other_customer = session.scalar(select(User).where(User.email == other_email))
            other_headers = {
                "Authorization": f"Bearer {create_access_token(str(other_customer.id), other_customer.role)}"
            }

        with TestClient(app) as client:
            registration = client.post(
                "/auth/register",
                json={
                    "name": "Journey Customer",
                    "email": "journey-customer@eventflow-integration.test",
                    "password": "valid-test-password-123",
                },
            )
            assert registration.status_code == 201, registration.text
            customer_email = registration.json()["email"]
            customer_headers = _auth_headers(client, customer_email, "valid-test-password-123")
            assert client.get("/auth/me", headers=customer_headers).json()["role"] == "customer"

            admin_headers = _auth_headers(client, admin_email, admin_password)
            assert client.get("/auth/me", headers=admin_headers).json()["role"] == "admin"

            event_payload = {
                "title": "PostgreSQL Admin Event",
                "description": "Created through the admin event endpoint.",
                "venue": "Disposable Test Hall, Bengaluru",
                "category": "Integration Test",
                "starts_at": (datetime.now(timezone.utc) + timedelta(days=45)).isoformat(),
                "ticket_price": "799.00",
                "total_seats": 20,
            }
            created = client.post("/events", json=event_payload, headers=admin_headers)
            assert created.status_code == 201, created.text
            event_id = created.json()["id"]
            assert created.json()["available_seats"] == 20
            assert client.post("/events", json=event_payload, headers=customer_headers).status_code == 403

            updated = client.patch(
                f"/events/{event_id}",
                json={"title": "PostgreSQL Admin Event Updated", "total_seats": 30},
                headers=admin_headers,
            )
            assert updated.status_code == 200, updated.text
            assert updated.json()["available_seats"] == 30
            customer_list = client.get("/events?category=Integration%20Test", headers=customer_headers)
            assert customer_list.status_code == 200
            assert any(item["id"] == event_id for item in customer_list.json())
            details = client.get(f"/events/{event_id}", headers=customer_headers)
            assert details.status_code == 200 and details.json()["title"] == "PostgreSQL Admin Event Updated"

            booking_response = client.post(
                "/bookings", json={"event_id": event_id, "quantity": 2}, headers=customer_headers
            )
            assert booking_response.status_code == 201, booking_response.text
            booking = booking_response.json()
            assert Decimal(booking["total_price"]) == Decimal("1598.00")
            assert client.get("/bookings", headers=customer_headers).json()[0]["id"] == booking["id"]
            assert client.post(
                f"/bookings/{booking['id']}/cancel", headers=other_headers
            ).status_code == 404
            cancel_url = f"/bookings/{booking['id']}/cancel"
            assert client.post(cancel_url, headers=customer_headers).status_code == 200
            assert client.post(cancel_url, headers=customer_headers).status_code == 409

            with TestSession() as session:
                session.expire_all()
                assert session.get(Event, event_id).available_seats == 30
                started = _insert_event(
                    session,
                    title="Started PostgreSQL Event",
                    starts_at=datetime.now(timezone.utc) - timedelta(minutes=1),
                )
                no_seats = _insert_event(session, title="Rollback PostgreSQL Event", seats=1)
                commit_failure = _insert_event(session, title="Commit Failure PostgreSQL Event", seats=2)
                race_event = _insert_event(session, title="Last PostgreSQL Seat", seats=1)
                started_id = started.id
                no_seats_id = no_seats.id
                commit_failure_id = commit_failure.id
                race_id = race_event.id

            for quantity in (0, -1):
                response = client.post(
                    "/bookings", json={"event_id": event_id, "quantity": quantity}, headers=customer_headers
                )
                assert response.status_code == 422

            assert client.post(
                "/bookings", json={"event_id": started_id, "quantity": 1}, headers=customer_headers
            ).status_code == 409
            assert client.post(
                "/bookings", json={"event_id": no_seats_id, "quantity": 2}, headers=customer_headers
            ).status_code == 409
            with TestSession() as session:
                assert session.get(Event, no_seats_id).available_seats == 1
                assert session.scalar(select(Booking).where(Booking.event_id == no_seats_id)) is None

                session.execute(
                    text(
                        f"""
                        CREATE FUNCTION eventflow_reject_test_booking() RETURNS trigger
                        LANGUAGE plpgsql AS $$
                        BEGIN
                          IF NEW.event_id = {int(commit_failure_id)} THEN
                            RAISE EXCEPTION 'simulated booking insert failure'
                              USING ERRCODE = 'check_violation';
                          END IF;
                          RETURN NEW;
                        END;
                        $$
                        """
                    )
                )
                session.execute(
                    text(
                        "CREATE TRIGGER eventflow_reject_test_booking "
                        "BEFORE INSERT ON bookings FOR EACH ROW "
                        "EXECUTE FUNCTION eventflow_reject_test_booking()"
                    )
                )
                session.commit()

            with TestClient(app, raise_server_exceptions=False) as failing_client:
                failed_booking = failing_client.post(
                    "/bookings",
                    json={"event_id": commit_failure_id, "quantity": 1},
                    headers=customer_headers,
                )
            assert failed_booking.status_code == 500
            with TestSession() as session:
                assert session.get(Event, commit_failure_id).available_seats == 2
                assert session.scalar(
                    select(Booking).where(Booking.event_id == commit_failure_id)
                ) is None
                session.execute(text("DROP TRIGGER eventflow_reject_test_booking ON bookings"))
                session.execute(text("DROP FUNCTION eventflow_reject_test_booking()"))
                session.commit()

            def race_booking(headers: dict[str, str]) -> int:
                with TestClient(app) as concurrent_client:
                    return concurrent_client.post(
                        "/bookings",
                        json={"event_id": race_id, "quantity": 1},
                        headers=headers,
                    ).status_code

            with ThreadPoolExecutor(max_workers=2) as pool:
                race_results = sorted(pool.map(race_booking, [customer_headers, other_headers]))
            assert race_results == [201, 409], race_results
            with TestSession() as session:
                assert session.get(Event, race_id).available_seats == 0
                assert len(session.scalars(select(Booking).where(Booking.event_id == race_id)).all()) == 1

            disposable = client.post(
                "/events", json={**event_payload, "title": "Disposable Admin Delete"}, headers=admin_headers
            )
            assert disposable.status_code == 201
            assert client.delete(f"/events/{disposable.json()['id']}", headers=admin_headers).status_code == 204

            bad_token = client.get("/auth/me", headers={"Authorization": "Bearer invalid.token.value"})
            expired_token = create_access_token(str(1), "customer", expires_delta=timedelta(seconds=-5))
            expired = client.get("/auth/me", headers={"Authorization": f"Bearer {expired_token}"})
            assert bad_token.status_code == 401
            assert expired.status_code == 401

        print(
            "PostgreSQL isolated-schema journeys passed: registration/login, admin create/edit/delete, "
            "customer denial, event discovery/details, booking totals/history, owner checks, "
            "duplicate cancellation, seat restoration, invalid quantities, started event, "
            "validation and commit-failure rollbacks, "
            f"last-seat race {race_results}, invalid/expired JWT. Schema: {schema} (will be removed)."
        )
    finally:
        app.dependency_overrides.pop(get_db, None)
        settings.JWT_SECRET_KEY = old_jwt_secret
        if test_engine is not None:
            test_engine.dispose()
        if schema.startswith(TEST_SCHEMA_PREFIX) and schema.replace("_", "").isalnum():
            with control_engine.begin() as connection:
                connection.execute(text(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE'))
        control_engine.dispose()


if __name__ == "__main__":
    run()
