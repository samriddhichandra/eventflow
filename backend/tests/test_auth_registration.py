import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import verify_password
from app.main import app
from app.models.user import User


@pytest.fixture
def client_and_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        with test_session() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client, test_session() as session:
        yield client, session
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_register_creates_customer_and_returns_safe_user_data(client_and_session):
    client, session = client_and_session

    response = client.post(
        "/auth/register",
        json={
            "name": "Ada Lovelace",
            "email": "ada@example.com",
            "password": "correct-horse-battery-staple",
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["name"] == "Ada Lovelace"
    assert payload["email"] == "ada@example.com"
    assert payload["role"] == "customer"
    assert "password" not in payload
    assert "password_hash" not in payload
    assert session.scalar(select(User).where(User.email == "ada@example.com"))


def test_register_rejects_duplicate_email(client_and_session):
    client, _ = client_and_session
    user_data = {
        "name": "Ada Lovelace",
        "email": "ada@example.com",
        "password": "correct-horse-battery-staple",
    }

    assert client.post("/auth/register", json=user_data).status_code == 201
    response = client.post("/auth/register", json=user_data)

    assert response.status_code == 409


def test_register_stores_a_hashed_password(client_and_session):
    client, session = client_and_session
    password = "correct-horse-battery-staple"

    response = client.post(
        "/auth/register",
        json={"name": "Ada Lovelace", "email": "ada@example.com", "password": password},
    )

    assert response.status_code == 201
    user = session.scalar(select(User).where(User.email == "ada@example.com"))
    assert user.password_hash != password
    assert len(user.password_hash) > 40
    assert verify_password(password, user.password_hash)
    assert not verify_password("wrong-password", user.password_hash)


def test_register_role_is_customer_by_default(client_and_session):
    client, session = client_and_session

    response = client.post(
        "/auth/register",
        json={
            "name": "Ada Lovelace",
            "email": "ada@example.com",
            "password": "strong-password",
            "role": "admin",
        },
    )

    assert response.status_code == 201
    user = session.scalar(select(User).where(User.email == "ada@example.com"))
    assert user.role == "customer"
    assert response.json()["role"] == "customer"
