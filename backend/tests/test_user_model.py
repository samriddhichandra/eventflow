from sqlalchemy import DateTime, Integer, String

from app.models.user import User


def test_user_table_has_expected_columns():
    expected_columns = {
        "id",
        "name",
        "email",
        "password_hash",
        "role",
        "created_at",
    }

    assert expected_columns.issubset(set(User.__table__.columns.keys()))


def test_user_id_is_primary_key():
    assert User.__table__.c.id.primary_key


def test_user_email_is_required_and_unique():
    email = User.__table__.c.email

    assert email.nullable is False
    assert email.unique is True


def test_password_hash_is_required():
    assert User.__table__.c.password_hash.nullable is False


def test_user_role_defaults_to_customer():
    role = User.__table__.c.role

    assert role.default is not None
    assert role.default.arg == "customer"


def test_user_created_at_is_timezone_aware_datetime():
    created_at = User.__table__.c.created_at

    assert isinstance(created_at.type, DateTime)
    assert created_at.type.timezone is True
