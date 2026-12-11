from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.database import Base
from app.core.seed_events import SAMPLE_EVENTS, seed_sample_events
from app.models.event import Event


def test_seed_creates_diverse_future_events_with_full_inventory_and_is_idempotent():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    try:
        with Session(engine) as session:
            unrelated = Event(
                title="Existing event remains untouched",
                description="An event created before seeding.",
                venue="Local Hall, Pune",
                category="Community",
                starts_at=datetime(2027, 3, 1, tzinfo=timezone.utc),
                ticket_price=150,
                total_seats=75,
                available_seats=40,
            )
            session.add(unrelated)
            session.commit()
            unrelated_id = unrelated.id

            assert seed_sample_events(session) == (15, 0)
            assert seed_sample_events(session) == (0, 15)

            assert all(item["starts_at"].tzinfo is not None for item in SAMPLE_EVENTS)
            events = list(
                session.scalars(
                    select(Event).where(Event.title.in_([item["title"] for item in SAMPLE_EVENTS]))
                )
            )
            assert len(events) == 15
            assert len({event.category for event in events}) == 7
            now = datetime.now(timezone.utc)
            for event in events:
                # SQLite drops timezone metadata on DateTime columns; the seed
                # values are aware and use the Asia/Kolkata UTC+05:30 offset.
                stored_start = event.starts_at.replace(
                    tzinfo=timezone(timedelta(hours=5, minutes=30))
                )
                assert stored_start > now
                assert 199 <= event.ticket_price <= 4999
                assert 50 <= event.total_seats <= 1000
                assert event.available_seats == event.total_seats

            existing = session.get(Event, unrelated_id)
            assert existing.available_seats == 40
            assert existing.total_seats == 75
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()
