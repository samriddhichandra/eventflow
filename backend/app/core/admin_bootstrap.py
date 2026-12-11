import re

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import User


_POSTGRES_ADMIN_BOOTSTRAP_LOCK = 721_904_311


def create_first_admin(
    session: Session,
    *,
    name: str,
    email: str,
    password: str,
) -> User:
    name = name.strip()
    email = email.strip().lower()
    if not name or len(name) > 150:
        raise ValueError("Admin name must be between 1 and 150 characters")
    if len(email) > 255 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise ValueError("Enter a valid email address")
    if len(password) < 12 or len(password) > 128:
        raise ValueError("Admin password must be between 12 and 128 characters")

    if session.bind.dialect.name == "postgresql":
        session.execute(
            text("SELECT pg_advisory_xact_lock(:lock_key)"),
            {"lock_key": _POSTGRES_ADMIN_BOOTSTRAP_LOCK},
        )

    existing_admin = session.scalar(select(User.id).where(User.role == "admin"))
    if existing_admin is not None:
        session.rollback()
        raise ValueError("An administrator account already exists")

    if session.scalar(select(User.id).where(User.email == email)) is not None:
        session.rollback()
        raise ValueError("An account with this email already exists")

    admin = User(
        name=name,
        email=email,
        password_hash=hash_password(password),
        role="admin",
    )
    session.add(admin)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise ValueError("Could not create the initial administrator") from exc
    session.refresh(admin)
    return admin
