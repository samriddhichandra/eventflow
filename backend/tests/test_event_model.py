from sqlalchemy import DateTime, Numeric

from app.models.event import Event


def test_event_table_has_expected_columns():
    expected_columns = {
        "id",
        "title",
        "description",
        "venue",
        "category",
        "starts_at",
        "ticket_price",
        "total_seats",
        "available_seats",
        "created_at",
    }

    assert expected_columns.issubset(set(Event.__table__.columns.keys()))


def test_event_id_is_primary_key():
    assert Event.__table__.c.id.primary_key


def test_event_required_fields_are_not_nullable():
    required_fields = [
        "title",
        "venue",
        "category",
        "starts_at",
        "ticket_price",
        "total_seats",
        "available_seats",
    ]

    for field in required_fields:
        assert Event.__table__.c[field].nullable is False


def test_event_ticket_price_uses_numeric_type():
    price = Event.__table__.c.ticket_price

    assert isinstance(price.type, Numeric)


def test_event_dates_are_timezone_aware():
    assert isinstance(Event.__table__.c.starts_at.type, DateTime)
    assert Event.__table__.c.starts_at.type.timezone is True

    assert isinstance(Event.__table__.c.created_at.type, DateTime)
    assert Event.__table__.c.created_at.type.timezone is True


def test_event_seat_counts_have_non_negative_constraints():
    constraints = [
        str(constraint.sqltext)
        for constraint in Event.__table__.constraints
        if hasattr(constraint, "sqltext")
    ]

    assert any("total_seats" in item for item in constraints)
    assert any("available_seats" in item for item in constraints)
