
from datetime import datetime, timedelta, timezone

import jwt

from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from app.core.config import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES
)


password_hasher = PasswordHash.recommended()


# 1. Hash password
def hash_password(password: str) -> str:

    return password_hasher.hash(password)


# 2. Verify password
def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    try:
        return password_hasher.verify(
            plain_password,
            hashed_password
        )

    except Exception:
        return False


# 3. Generate JWT access token
def create_access_token(user_id: int) -> str:

    now = datetime.now(timezone.utc)

    expire = now + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expire,
        "type": "access"
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )


# 4. Decode and validate JWT token
def decode_access_token(token: str) -> int:

    try:

        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            options={
                "require": [
                    "sub",
                    "iat",
                    "exp",
                    "type"
                ]
            }
        )

        if payload.get("type") != "access":
            raise ValueError("Invalid token type")

        user_id = int(payload["sub"])

        if user_id <= 0:
            raise ValueError("Invalid user ID")

        return user_id

    except (InvalidTokenError, ValueError, TypeError):
        raise ValueError(
            "Invalid or expired access token"
        ) from None
