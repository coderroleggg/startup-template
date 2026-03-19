from __future__ import annotations

from decimal import Decimal
from typing import cast

from beartype import beartype

from app.database import DbSession
from app.models.credit import Credit, credit_from_row


@beartype
async def create_credit(
    db: DbSession,
    *,
    user_id: int,
    amount: Decimal,
    credit_type: str,
    description: str,
    job_id: str | None = None,
    transaction_id: str | None = None,
) -> Credit:
    """Insert a signed credit transaction row."""
    row = await db.fetchrow(
        """
        INSERT INTO credits (
            user_id,
            amount,
            type,
            description,
            job_id,
            transaction_id
        )
        VALUES ($1, $2, $3, $4, $5, $6)
        RETURNING
            id,
            user_id,
            amount,
            type,
            description,
            job_id,
            transaction_id,
            created_at,
            updated_at
        """,
        user_id,
        amount,
        credit_type,
        description,
        job_id,
        transaction_id,
    )
    if row is None:
        raise RuntimeError("Failed to create credit transaction")
    return credit_from_row(row)


@beartype
async def get_user_total_credits(db: DbSession, user_id: int) -> Decimal:
    """Return current balance as SUM(amount)."""
    value = await db.fetchval(
        """
        SELECT COALESCE(SUM(amount), 0)
        FROM credits
        WHERE user_id = $1
        """,
        user_id,
    )
    return cast(Decimal, value)


@beartype
async def get_user_credits(
    db: DbSession,
    user_id: int,
    *,
    page: int = 1,
    per_page: int = 20,
    credit_type: str | None = None,
) -> tuple[list[Credit], int]:
    """Return paginated credit history with optional type filter."""
    offset = (page - 1) * per_page

    if credit_type is None:
        rows = await db.fetch(
            """
            SELECT
                id,
                user_id,
                amount,
                type,
                description,
                job_id,
                transaction_id,
                created_at,
                updated_at
            FROM credits
            WHERE user_id = $1
            ORDER BY created_at DESC
            OFFSET $2
            LIMIT $3
            """,
            user_id,
            offset,
            per_page,
        )
        total_value = await db.fetchval(
            """
            SELECT COUNT(*)
            FROM credits
            WHERE user_id = $1
            """,
            user_id,
        )
    else:
        rows = await db.fetch(
            """
            SELECT
                id,
                user_id,
                amount,
                type,
                description,
                job_id,
                transaction_id,
                created_at,
                updated_at
            FROM credits
            WHERE user_id = $1 AND type = $2
            ORDER BY created_at DESC
            OFFSET $3
            LIMIT $4
            """,
            user_id,
            credit_type,
            offset,
            per_page,
        )
        total_value = await db.fetchval(
            """
            SELECT COUNT(*)
            FROM credits
            WHERE user_id = $1 AND type = $2
            """,
            user_id,
            credit_type,
        )

    return [credit_from_row(row) for row in rows], cast(int, total_value)


@beartype
async def check_transaction_exists(db: DbSession, transaction_id: str) -> bool:
    """Check if a payment transaction was already processed."""
    value = await db.fetchval(
        """
        SELECT EXISTS(
            SELECT 1
            FROM credits
            WHERE transaction_id = $1
        )
        """,
        transaction_id,
    )
    return bool(value)


@beartype
async def user_has_credits(db: DbSession, user_id: int) -> bool:
    """Check whether a user already has credit rows."""
    value = await db.fetchval(
        """
        SELECT EXISTS(
            SELECT 1
            FROM credits
            WHERE user_id = $1
        )
        """,
        user_id,
    )
    return bool(value)
