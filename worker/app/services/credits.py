from __future__ import annotations

import logging
from decimal import Decimal

from beartype import beartype
from sqlalchemy import func, select

from app.database import async_session_factory
from app.models.credit import Credit, CreditType

logger = logging.getLogger(__name__)


@beartype
async def deduct_credits(
    user_id: int,
    amount: float,
    job_id: str,
    description: str,
) -> None:
    """Insert a negative credit transaction for a completed job.

    Follows the ledger-style accounting model: every balance change
    is a signed row. Deductions are negative amounts with type=JOB.

    Args:
        user_id: The user whose credits to deduct.
        amount: The positive number of credits used (will be stored as negative).
        job_id: The job ID this deduction is linked to.
        description: Human-readable reason for the deduction.
    """
    async with async_session_factory() as session:
        async with session.begin():
            credit = Credit(
                user_id=user_id,
                amount=Decimal(str(-amount)),
                type=CreditType.JOB.value,
                description=description,
                job_id=job_id,
            )
            session.add(credit)

    logger.info(
        "Deducted %.6f credits from user %d for job %s",
        amount,
        user_id,
        job_id,
    )


@beartype
async def get_user_balance(user_id: int) -> Decimal:
    """Get the current credit balance for a user.

    Balance is always computed as SUM(amount) over all credit rows --
    never stored as a separate mutable column.

    Args:
        user_id: The user whose balance to query.

    Returns:
        The total credit balance (may be negative if over-spent).
    """
    async with async_session_factory() as session:
        result = await session.execute(
            select(func.coalesce(func.sum(Credit.amount), Decimal("0")))
            .where(Credit.user_id == user_id)
        )
        balance: Decimal = result.scalar_one()
        return balance
