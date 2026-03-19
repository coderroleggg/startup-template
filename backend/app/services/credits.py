from __future__ import annotations

from decimal import Decimal

from beartype import beartype
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.credit import Credit


@beartype
async def create_credit(
    db: AsyncSession,
    *,
    user_id: int,
    amount: Decimal,
    credit_type: str,
    description: str,
    job_id: str | None = None,
    transaction_id: str | None = None,
) -> Credit:
    """Insert a signed credit transaction row."""
    credit = Credit(
        user_id=user_id,
        amount=amount,
        type=credit_type,
        description=description,
        job_id=job_id,
        transaction_id=transaction_id,
    )
    db.add(credit)
    await db.flush()
    await db.refresh(credit)
    return credit


@beartype
async def get_user_total_credits(db: AsyncSession, user_id: int) -> Decimal:
    """Return current balance as SUM(amount) -- never cached."""
    result = await db.execute(
        select(func.coalesce(func.sum(Credit.amount), Decimal("0"))).where(
            Credit.user_id == user_id
        )
    )
    total: Decimal = result.scalar_one()
    return total


@beartype
async def get_user_credits(
    db: AsyncSession,
    user_id: int,
    *,
    page: int = 1,
    per_page: int = 20,
    credit_type: str | None = None,
) -> tuple[list[Credit], int]:
    """Return paginated credit history with optional type filter."""
    query = select(Credit).where(Credit.user_id == user_id)
    count_query = select(func.count(Credit.id)).where(Credit.user_id == user_id)

    if credit_type is not None:
        query = query.where(Credit.type == credit_type)
        count_query = count_query.where(Credit.type == credit_type)

    query = query.order_by(Credit.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)

    result = await db.execute(query)
    items = list(result.scalars().all())

    count_result = await db.execute(count_query)
    total: int = count_result.scalar_one()

    return items, total


@beartype
async def check_transaction_exists(db: AsyncSession, transaction_id: str) -> bool:
    """Check if a transaction_id already exists (for payment deduplication)."""
    result = await db.execute(
        select(func.count(Credit.id)).where(Credit.transaction_id == transaction_id)
    )
    count: int = result.scalar_one()
    return count > 0


@beartype
async def user_has_credits(db: AsyncSession, user_id: int) -> bool:
    """Check if a user has any credit rows (for signup bonus dedup)."""
    result = await db.execute(
        select(func.count(Credit.id)).where(Credit.user_id == user_id)
    )
    count: int = result.scalar_one()
    return count > 0
