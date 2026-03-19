from __future__ import annotations

import datetime

from beartype import beartype
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@beartype
def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    result: str = pwd_context.hash(password)
    return result


@beartype
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a hash."""
    result: bool = pwd_context.verify(plain_password, hashed_password)
    return result


@beartype
def create_access_token(data: dict[str, str | int | datetime.datetime]) -> str:
    """Create a JWT access token with expiration."""
    to_encode = data.copy()
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(
        minutes=settings.access_token_expire_minutes
    )
    to_encode["exp"] = expire
    encoded_jwt: str = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.algorithm
    )
    return encoded_jwt


@beartype
def decode_access_token(token: str) -> dict[str, str | int] | None:
    """Decode and validate a JWT access token. Returns payload or None."""
    try:
        payload: dict[str, str | int] = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        return payload
    except JWTError:
        return None
