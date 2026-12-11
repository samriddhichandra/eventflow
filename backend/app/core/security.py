import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone

from app.core.config import settings


_PASSWORD_HASH_ALGORITHM = "pbkdf2_sha256"
_PASSWORD_HASH_ITERATIONS = 600_000
_PASSWORD_SALT_BYTES = 16
_JWT_ALGORITHM = "HS256"


class InvalidTokenError(ValueError):
    pass


def _jwt_secret() -> bytes:
    secret = settings.JWT_SECRET_KEY
    if (
        secret is None
        or len(secret.encode("utf-8")) < 32
        or secret.lower().startswith("replace-with-")
    ):
        raise RuntimeError("JWT_SECRET_KEY must be configured with at least 32 characters")
    return secret.encode("utf-8")


def _base64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _base64url_decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def create_access_token(
    subject: str,
    role: str,
    expires_delta: timedelta | None = None,
) -> str:
    now = datetime.now(timezone.utc)
    expires_at = now + (
        expires_delta or timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    header = {"alg": _JWT_ALGORITHM, "typ": "JWT"}
    payload = {
        "sub": subject,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
    }
    signing_input = ".".join(
        (
            _base64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8")),
            _base64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8")),
        )
    )
    signature = hmac.new(_jwt_secret(), signing_input.encode("ascii"), hashlib.sha256).digest()
    return f"{signing_input}.{_base64url_encode(signature)}"


def decode_access_token(token: str) -> dict[str, object]:
    try:
        encoded_header, encoded_payload, encoded_signature = token.split(".")
        header = json.loads(_base64url_decode(encoded_header))
        payload = json.loads(_base64url_decode(encoded_payload))
        signature = _base64url_decode(encoded_signature)
        signing_input = f"{encoded_header}.{encoded_payload}"
        expected_signature = hmac.new(
            _jwt_secret(), signing_input.encode("ascii"), hashlib.sha256
        ).digest()
        if not hmac.compare_digest(signature, expected_signature):
            raise InvalidTokenError("Invalid token signature")
        if not isinstance(header, dict) or header.get("alg") != _JWT_ALGORITHM:
            raise InvalidTokenError("Unsupported token algorithm")
        if not isinstance(payload, dict):
            raise InvalidTokenError("Invalid token payload")
        if not isinstance(payload.get("sub"), str) or not payload["sub"]:
            raise InvalidTokenError("Missing token subject")
        if not isinstance(payload.get("exp"), int):
            raise InvalidTokenError("Missing token expiration")
        if payload["exp"] <= int(datetime.now(timezone.utc).timestamp()):
            raise InvalidTokenError("Token has expired")
    except RuntimeError:
        raise
    except InvalidTokenError:
        raise
    except (ValueError, TypeError, KeyError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InvalidTokenError("Malformed token") from exc
    return payload


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(_PASSWORD_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        _PASSWORD_HASH_ITERATIONS,
    )
    return "$".join(
        (
            _PASSWORD_HASH_ALGORITHM,
            str(_PASSWORD_HASH_ITERATIONS),
            salt.hex(),
            digest.hex(),
        )
    )


def verify_password(password: str, password_hash: str) -> bool:
    try:
        algorithm, iterations, salt_hex, digest_hex = password_hash.split("$", 3)
        if algorithm != _PASSWORD_HASH_ALGORITHM:
            return False
        expected_digest = bytes.fromhex(digest_hex)
        salt = bytes.fromhex(salt_hex)
        actual_digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            int(iterations),
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(actual_digest, expected_digest)
