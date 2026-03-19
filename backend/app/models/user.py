from __future__ import annotations

import datetime
from dataclasses import dataclass
from typing import cast

from beartype import beartype


@dataclass
class User:
    """User account DTO."""

    id: int
    email: str
    name: str | None
    profile_picture: str | None
    google_id: str | None
    is_active: bool
    created_at: datetime.datetime
    updated_at: datetime.datetime


@dataclass
class UserToken:
    """Stored access and refresh token pair."""

    id: int
    user_id: int
    access_token: str
    expires_at: datetime.datetime
    refresh_token: str
    refresh_token_expires_at: datetime.datetime
    created_at: datetime.datetime
    updated_at: datetime.datetime


@beartype
def user_from_row(row: object) -> User:
    """Map a database row to a user DTO."""
    record = cast(dict[str, object], row)
    return User(
        id=cast(int, record["id"]),
        email=cast(str, record["email"]),
        name=cast(str | None, record["name"]),
        profile_picture=cast(str | None, record["profile_picture"]),
        google_id=cast(str | None, record["google_id"]),
        is_active=cast(bool, record["is_active"]),
        created_at=cast(datetime.datetime, record["created_at"]),
        updated_at=cast(datetime.datetime, record["updated_at"]),
    )


@beartype
def user_token_from_row(row: object) -> UserToken:
    """Map a database row to a user token DTO."""
    record = cast(dict[str, object], row)
    return UserToken(
        id=cast(int, record["id"]),
        user_id=cast(int, record["user_id"]),
        access_token=cast(str, record["access_token"]),
        expires_at=cast(datetime.datetime, record["expires_at"]),
        refresh_token=cast(str, record["refresh_token"]),
        refresh_token_expires_at=cast(
            datetime.datetime,
            record["refresh_token_expires_at"],
        ),
        created_at=cast(datetime.datetime, record["created_at"]),
        updated_at=cast(datetime.datetime, record["updated_at"]),
    )
