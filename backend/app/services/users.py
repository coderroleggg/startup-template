from __future__ import annotations

import datetime

from beartype import beartype

from app.database import DbSession
from app.models.user import User, UserToken, user_from_row, user_token_from_row


@beartype
async def get_user_by_email(db: DbSession, email: str) -> User | None:
    """Fetch a user by email."""
    row = await db.fetchrow(
        """
        SELECT
            id,
            email,
            name,
            profile_picture,
            google_id,
            is_active,
            created_at,
            updated_at
        FROM users
        WHERE email = $1
        """,
        email,
    )
    if row is None:
        return None
    return user_from_row(row)


@beartype
async def upsert_google_user(
    db: DbSession,
    *,
    email: str,
    name: str,
    profile_picture: str,
    google_id: str,
) -> User:
    """Insert or update a Google-authenticated user."""
    row = await db.fetchrow(
        """
        INSERT INTO users (
            email,
            name,
            profile_picture,
            google_id,
            is_active
        )
        VALUES ($1, $2, $3, $4, TRUE)
        ON CONFLICT (email) DO UPDATE
        SET
            name = EXCLUDED.name,
            profile_picture = EXCLUDED.profile_picture,
            google_id = EXCLUDED.google_id,
            is_active = TRUE,
            updated_at = NOW()
        RETURNING
            id,
            email,
            name,
            profile_picture,
            google_id,
            is_active,
            created_at,
            updated_at
        """,
        email,
        name,
        profile_picture,
        google_id,
    )
    if row is None:
        raise RuntimeError("Failed to upsert user")
    return user_from_row(row)


@beartype
async def lock_user(db: DbSession, user_id: int) -> None:
    """Lock a user row to serialize balance-sensitive operations."""
    await db.fetchrow(
        """
        SELECT id
        FROM users
        WHERE id = $1
        FOR UPDATE
        """,
        user_id,
    )


@beartype
async def create_user_token(
    db: DbSession,
    *,
    user_id: int,
    access_token: str,
    expires_at: datetime.datetime,
    refresh_token: str,
    refresh_token_expires_at: datetime.datetime,
) -> UserToken:
    """Insert a new token pair for a user."""
    row = await db.fetchrow(
        """
        INSERT INTO user_tokens (
            user_id,
            access_token,
            expires_at,
            refresh_token,
            refresh_token_expires_at
        )
        VALUES ($1, $2, $3, $4, $5)
        RETURNING
            id,
            user_id,
            access_token,
            expires_at,
            refresh_token,
            refresh_token_expires_at,
            created_at,
            updated_at
        """,
        user_id,
        access_token,
        expires_at,
        refresh_token,
        refresh_token_expires_at,
    )
    if row is None:
        raise RuntimeError("Failed to create user token")
    return user_token_from_row(row)


@beartype
async def get_user_token_by_refresh_token(
    db: DbSession,
    refresh_token: str,
) -> UserToken | None:
    """Fetch a token pair by refresh token."""
    row = await db.fetchrow(
        """
        SELECT
            id,
            user_id,
            access_token,
            expires_at,
            refresh_token,
            refresh_token_expires_at,
            created_at,
            updated_at
        FROM user_tokens
        WHERE refresh_token = $1
        """,
        refresh_token,
    )
    if row is None:
        return None
    return user_token_from_row(row)


@beartype
async def update_user_token_pair(
    db: DbSession,
    *,
    token_id: int,
    access_token: str,
    expires_at: datetime.datetime,
    refresh_token: str,
    refresh_token_expires_at: datetime.datetime,
) -> UserToken:
    """Replace an existing token pair."""
    row = await db.fetchrow(
        """
        UPDATE user_tokens
        SET
            access_token = $2,
            expires_at = $3,
            refresh_token = $4,
            refresh_token_expires_at = $5,
            updated_at = NOW()
        WHERE id = $1
        RETURNING
            id,
            user_id,
            access_token,
            expires_at,
            refresh_token,
            refresh_token_expires_at,
            created_at,
            updated_at
        """,
        token_id,
        access_token,
        expires_at,
        refresh_token,
        refresh_token_expires_at,
    )
    if row is None:
        raise RuntimeError("Failed to update user token")
    return user_token_from_row(row)


@beartype
async def delete_user_token_by_id(db: DbSession, token_id: int) -> None:
    """Delete a single token row."""
    await db.execute("DELETE FROM user_tokens WHERE id = $1", token_id)


@beartype
async def delete_user_tokens_by_user_id(db: DbSession, user_id: int) -> None:
    """Delete all tokens for a user."""
    await db.execute("DELETE FROM user_tokens WHERE user_id = $1", user_id)
