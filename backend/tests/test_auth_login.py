import base64
import hashlib
import hmac
import json
from datetime import datetime, timezone

from app.core.security import hash_password
from app.models.user import User


PASSWORD = "correct-horse-battery-staple"


def create_user(session):
    user = User(
        name="Ada Lovelace",
        email="ada@example.com",
        password_hash=hash_password(PASSWORD),
    )
    session.add(user)
    session.commit()
    return user


def test_login_succeeds_with_correct_credentials(client_and_session):
    client, session = client_and_session
    user = create_user(session)

    response = client.post(
        "/auth/login",
        json={"email": user.email, "password": PASSWORD},
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]
    me_response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {response.json()['access_token']}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == user.email


def test_login_rejects_incorrect_password(client_and_session):
    client, session = client_and_session
    user = create_user(session)

    response = client.post(
        "/auth/login",
        json={"email": user.email, "password": "incorrect-password"},
    )

    assert response.status_code == 401


def test_login_rejects_unknown_email(client_and_session):
    client, _ = client_and_session

    response = client.post(
        "/auth/login",
        json={"email": "unknown@example.com", "password": PASSWORD},
    )

    assert response.status_code == 401


def test_login_jwt_has_identity_and_expiration(client_and_session):
    client, session = client_and_session
    user = create_user(session)

    response = client.post(
        "/auth/login",
        json={"email": user.email, "password": PASSWORD},
    )

    assert response.status_code == 200
    encoded_header, encoded_payload, _ = response.json()["access_token"].split(".")
    payload = json.loads(
        base64.urlsafe_b64decode(encoded_payload + "=" * (-len(encoded_payload) % 4))
    )
    now = datetime.now(timezone.utc).timestamp()
    assert payload["sub"] == str(user.id)
    assert payload["role"] == "customer"
    assert payload["iat"] <= now < payload["exp"]
    assert json.loads(
        base64.urlsafe_b64decode(encoded_header + "=" * (-len(encoded_header) % 4))
    )["alg"] == "HS256"


def test_me_rejects_invalid_and_expired_tokens(client_and_session):
    client, _ = client_and_session
    secret = "test-secret-that-is-long-enough-for-jwt"

    def signed_token(expiration):
        encode = lambda value: base64.urlsafe_b64encode(
            json.dumps(value, separators=(",", ":")).encode()
        ).rstrip(b"=").decode()
        header = encode({"alg": "HS256", "typ": "JWT"})
        payload = encode({"sub": "1", "role": "customer", "exp": expiration})
        message = f"{header}.{payload}"
        signature = hmac.new(secret.encode(), message.encode(), hashlib.sha256).digest()
        return f"{message}.{base64.urlsafe_b64encode(signature).rstrip(b'=').decode()}"

    invalid_response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer malformed.token.value"},
    )
    expired_response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {signed_token(1)}"},
    )

    assert invalid_response.status_code == 401
    assert expired_response.status_code == 401
