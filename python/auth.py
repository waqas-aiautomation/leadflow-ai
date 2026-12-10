
import base64
import hashlib
import hmac
import json
import time

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from config import (
    ADMIN_USERNAME,
    ADMIN_PASSWORD_HASH,
    ADMIN_TOKEN_SECRET,
    ADMIN_TOKEN_EXPIRE_MINUTES
)

security = HTTPBearer(auto_error=False)

PBKDF2_ITERATIONS = 600000


def verify_admin_password(password: str) -> bool:
    """Verify the admin password against its stored PBKDF2 hash."""

    if not ADMIN_PASSWORD_HASH:
        return False

    try:
        salt, stored_hash = ADMIN_PASSWORD_HASH.split(":", 1)

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            PBKDF2_ITERATIONS
        ).hex()

        return hmac.compare_digest(calculated_hash, stored_hash)

    except (ValueError, TypeError):
        return False


def encode_data(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")


def decode_data(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_access_token(username: str) -> str:
    """Create a signed token with an expiration time."""

    if not ADMIN_TOKEN_SECRET:
        raise RuntimeError("Admin token secret is not configured.")

    payload = {
        "sub": username,
        "exp": int(time.time()) + ADMIN_TOKEN_EXPIRE_MINUTES * 60
    }

    encoded_payload = encode_data(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    )

    signature = hmac.new(
        ADMIN_TOKEN_SECRET.encode("utf-8"),
        encoded_payload.encode("utf-8"),
        hashlib.sha256
    ).digest()

    encoded_signature = encode_data(signature)

    return f"{encoded_payload}.{encoded_signature}"


def require_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(security)
):
    """Protect admin endpoints using a valid bearer token."""

    unauthorized = HTTPException(
        status_code=401,
        detail="Authentication required. Please log in again.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    if credentials.scheme.lower() != "bearer":
        raise unauthorized

    if not ADMIN_TOKEN_SECRET or not ADMIN_USERNAME:
        raise unauthorized

    try:
        encoded_payload, encoded_signature = credentials.credentials.split(".")

        expected_signature = hmac.new(
            ADMIN_TOKEN_SECRET.encode("utf-8"),
            encoded_payload.encode("utf-8"),
            hashlib.sha256
        ).digest()

        received_signature = decode_data(encoded_signature)

        if not hmac.compare_digest(expected_signature, received_signature):
            raise unauthorized

        payload = json.loads(decode_data(encoded_payload))

        if payload.get("sub") != ADMIN_USERNAME:
            raise unauthorized

        if not isinstance(payload.get("exp"), int):
            raise unauthorized

        if payload["exp"] <= int(time.time()):
            raise unauthorized

        return ADMIN_USERNAME

    except HTTPException:
        raise

    except Exception:
        raise unauthorized
