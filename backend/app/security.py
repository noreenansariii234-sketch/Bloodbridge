
import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

JWT_ALGORITHM = "HS256"
JWT_ACCESS_TOKEN_MINUTES = 30
PASSWORD_HASH_ITERATIONS = 600_000
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not JWT_SECRET_KEY or len(JWT_SECRET_KEY) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must be set and contain at least 32 characters."
    )


def _b64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _b64url_decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(
        value + "=" * (-len(value) % 4)
    )


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS
    )

    return "$".join([
        "pbkdf2_sha256",
        str(PASSWORD_HASH_ITERATIONS),
        _b64url_encode(salt),
        _b64url_encode(digest)
    ])


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations_text, salt_text, digest_text = (
            stored_hash.split("$")
        )

        if algorithm != "pbkdf2_sha256":
            return False

        iterations = int(iterations_text)

        if not 100_000 <= iterations <= 2_000_000:
            return False

        salt = _b64url_decode(salt_text)
        expected_digest = _b64url_decode(digest_text)

        actual_digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations
        )

        return hmac.compare_digest(
            actual_digest,
            expected_digest
        )

    except (ValueError, TypeError, AttributeError):
        return False


def create_access_token(subject: str, role: str) -> str:
    now = int(time.time())

    header = {
        "alg": JWT_ALGORITHM,
        "typ": "JWT"
    }

    payload = {
        "sub": subject,
        "role": role,
        "iat": now,
        "exp": now + JWT_ACCESS_TOKEN_MINUTES * 60
    }

    header_part = _b64url_encode(
        json.dumps(header, separators=(",", ":")).encode("utf-8")
    )

    payload_part = _b64url_encode(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    )

    signing_input = f"{header_part}.{payload_part}".encode("ascii")

    signature = hmac.new(
        JWT_SECRET_KEY.encode("utf-8"),
        signing_input,
        hashlib.sha256
    ).digest()

    return (
        f"{header_part}.{payload_part}."
        f"{_b64url_encode(signature)}"
    )


def decode_access_token(token: str) -> dict:
    try:
        header_part, payload_part, signature_part = token.split(".")

        header = json.loads(_b64url_decode(header_part))
        payload = json.loads(_b64url_decode(payload_part))

        if header.get("alg") != JWT_ALGORITHM:
            raise ValueError("Invalid algorithm")

        if header.get("typ") != "JWT":
            raise ValueError("Invalid token type")

        signing_input = f"{header_part}.{payload_part}".encode("ascii")

        expected_signature = hmac.new(
            JWT_SECRET_KEY.encode("utf-8"),
            signing_input,
            hashlib.sha256
        ).digest()

        actual_signature = _b64url_decode(signature_part)

        if not hmac.compare_digest(
            expected_signature,
            actual_signature
        ):
            raise ValueError("Invalid signature")

        if not isinstance(payload.get("sub"), str):
            raise ValueError("Invalid subject")

        if not payload["sub"]:
            raise ValueError("Missing subject")

        if int(payload.get("exp", 0)) <= int(time.time()):
            raise ValueError("Token expired")

        return payload

    except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid or expired access token") from exc

 