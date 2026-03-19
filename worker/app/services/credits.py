# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false, reportUnknownArgumentType=false

from __future__ import annotations

import logging
from decimal import Decimal
from typing import cast

from beartype import beartype

from app.database import get_pool
from app.models.credit import CreditType

logger = logging.getLogger(__name__)


@beartype
async def create_job_credit(
    user_id: int,
    amount: Decimal,
    job_id: str,
    description: str,
) -> None:
    """Insert a signed credit transaction for a job."""
    pool = await get_pool()
    async with pool.acquire() as connection:
        await connection.execute(
            """
            INSERT INTO credits (
                user_id,
                amount,
                type,
                description,
                job_id
            )
            VALUES ($1, $2, $3, $4, $5)
            """,
            user_id,
            amount,
            CreditType.JOB.value,
            description,
            job_id,
        )

    logger.info(
        "Created job credit entry amount=%s user=%d job=%s",
        amount,
        user_id,
        job_id,
    )


@beartype
async def get_user_balance(user_id: int) -> Decimal:
    """Get the current credit balance for a user."""
    pool = await get_pool()
    async with pool.acquire() as connection:
        value = await connection.fetchval(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM credits
            WHERE user_id = $1
            """,
            user_id,
        )
    return cast(Decimal, value)
