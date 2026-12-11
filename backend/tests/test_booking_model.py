from sqlalchemy import DateTime, Numeric

from app.models.booking import Booking


def test_booking_table_has_expected_columns():
    expected_columns = {
        "id",
        "user_id",
        "event_id",
        "quantity",
        "ticket_price",
        "status",
        "created_at",
    }

    actual_columns = set(Booking.__table__.columns.keys())

    assert expected_columns.issubset(actual_columns)


def test_booking_id_is_primary_key():
    assert Booking.__table__.c.id.primary_key


def test_booking_has_user_and_event_foreign_keys():
    foreign_keys = {
        foreign_key.target_fullname
        for column in Booking.__table__.columns
        for foreign_key in column.foreign_keys
    }

    assert "users.id" in foreign_keys
    assert "events.id" in foreign_keys


def test_booking_quantity_must_be_positive():
    constraints = [
        str(constraint.sqltext)
        for constraint in Booking.__table__.constraints
        if hasattr(constraint, "sqltext")
    ]

    assert any("quantity" in item and ">" in item for item in constraints)


def test_booking_ticket_price_uses_numeric_type():
    assert isinstance(Booking.__table__.c.ticket_price.type, Numeric)


def test_booking_status_defaults_to_confirmed():
    status_column = Booking.__table__.c.status

    assert status_column.default is not None
    assert status_column.default.arg == "confirmed"


def test_booking_created_at_is_timezone_aware():
    created_at = Booking.__table__.c.created_at

    assert isinstance(created_at.type, DateTime)
    assert created_at.type.timezone is True
