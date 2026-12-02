"""
Password hashing and signed bearer token utilities using Python stdlib.

What:
    Provides scrypt password hashing/verification and HMAC-SHA256 signed
    access tokens with expiration timestamps.

Why:
    Avoids unnecessary third-party crypto/JWT dependencies while still using
    strong key derivation (scrypt) and constant-time comparisons.
"""

import base64
import hashlib
import hmac
import json
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from app.core.exceptions import AuthenticationError

_SCRYPT_N = 2**14
_SCRYPT_R = 8
_SCRYPT_P = 1
_SCRYPT_DKLEN = 32


def hash_password(password: str) -> str:
    """
    Hash a plaintext password using scrypt with a random 16-byte salt.

    Args:
        password: Raw user password.

    Returns:
        str: Encoded hash string in the form ``scrypt$<salt_b64>$<hash_b64>``.
    """
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=_SCRYPT_DKLEN,
    )
    salt_b64 = base64.urlsafe_b64encode(salt).decode("ascii")
    hash_b64 = base64.urlsafe_b64encode(derived).decode("ascii")
    return f"scrypt${salt_b64}${hash_b64}"


def verify_password(password: str, stored_hash: str) -> bool:
    """
    Verify a plaintext password against a stored scrypt hash.

    Args:
        password: Raw candidate password.
        stored_hash: Stored hash produced by hash_password().

    Returns:
        bool: True if the password matches, False otherwise.
    """
    parts = stored_hash.split("$")
    if len(parts) != 3 or parts[0] != "scrypt":
        return False

    try:
        salt = base64.urlsafe_b64decode(parts[1].encode("ascii"))
        expected = base64.urlsafe_b64decode(parts[2].encode("ascii"))
    except ValueError:
        return False

    candidate = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=len(expected),
    )
    return hmac.compare_digest(candidate, expected)


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode((data + padding).encode("ascii"))


def create_access_token(
    user_id: uuid.UUID,
    *,
    secret_key: str,
    ttl_minutes: int,
) -> str:
    """
    Create an HMAC-SHA256 signed access token for an authenticated user.

    Args:
        user_id: Authenticated user UUID.
        secret_key: Application signing secret.
        ttl_minutes: Token lifetime in minutes.

    Returns:
        str: Signed token string ``<payload_b64>.<signature_b64>``.
    """
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=ttl_minutes)).timestamp()),
    }
    payload_bytes = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    payload_b64 = _b64url_encode(payload_bytes)
    signature = hmac.new(
        secret_key.encode("utf-8"),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).digest()
    return f"{payload_b64}.{_b64url_encode(signature)}"


def decode_access_token(token: str, *, secret_key: str) -> uuid.UUID:
    """
    Verify an access token's signature and expiration, returning the user UUID.

    Args:
        token: Bearer token string.
        secret_key: Application signing secret.

    Returns:
        uuid.UUID: Subject user ID from the verified token.

    Raises:
        AuthenticationError: If the token is malformed, tampered with, or expired.
    """
    parts = token.split(".")
    if len(parts) != 2:
        raise AuthenticationError("Invalid authentication token.")

    payload_b64, sig_b64 = parts
    expected_sig = hmac.new(
        secret_key.encode("utf-8"),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).digest()

    try:
        provided_sig = _b64url_decode(sig_b64)
        payload_raw = _b64url_decode(payload_b64)
        payload = json.loads(payload_raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AuthenticationError("Invalid authentication token.") from exc

    if not hmac.compare_digest(provided_sig, expected_sig):
        raise AuthenticationError("Invalid authentication token.")

    exp = payload.get("exp")
    sub = payload.get("sub")
    if not isinstance(exp, int) or not isinstance(sub, str):
        raise AuthenticationError("Invalid authentication token.")

    if datetime.now(UTC).timestamp() >= exp:
        raise AuthenticationError("Authentication token has expired.")

    try:
        return uuid.UUID(sub)
    except ValueError as exc:
        raise AuthenticationError("Invalid authentication token.") from exc
