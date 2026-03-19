from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import Any

from beartype import beartype
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import Job


@beartype
async def create_job(
    db: AsyncSession,
    *,
    user_id: int,
    job_type: str,
    input_data: dict[str, Any],
    pipeline_id: str | None = None,
    dependent_on_jobs: list[str] | None = None,
    required_credits: Decimal | None = None,
) -> Job:
    """Create a new job with status=queued."""
    job = Job(
        id=str(uuid.uuid4()),
        type=job_type,
        status="queued",
        user_id=user_id,
        pipeline_id=pipeline_id,
        input_data=input_data,
        dependent_on_jobs=dependent_on_jobs,
        required_credits=required_credits,
        is_active=True,
    )
    db.add(job)
    await db.flush()
    await db.refresh(job)
    return job


@beartype
async def get_job(db: AsyncSession, job_id: str) -> Job | None:
    """Fetch a single job by ID."""
    result = await db.execute(select(Job).where(Job.id == job_id))
    return result.scalars().first()


@beartype
async def get_user_jobs(
    db: AsyncSession,
    user_id: int,
    *,
    page: int = 1,
    per_page: int = 20,
) -> tuple[list[Job], int]:
    """Return paginated jobs for a user."""
    query = (
        select(Job)
        .where(Job.user_id == user_id)
        .order_by(Job.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
    )
    result = await db.execute(query)
    items = list(result.scalars().all())

    count_result = await db.execute(
        select(func.count(Job.id)).where(Job.user_id == user_id)
    )
    total: int = count_result.scalar_one()

    return items, total


@beartype
async def cancel_job(db: AsyncSession, job: Job) -> Job:
    """Mark a job as cancelled by setting is_active=False."""
    job.is_active = False
    job.status = "cancelled"
    job.updated_at = datetime.datetime.now(datetime.UTC)
    await db.flush()
    await db.refresh(job)
    return job


@beartype
async def estimate_job_cost(
    db: AsyncSession,  # noqa: ARG001
    job: Job,
) -> Decimal:
    """Return the estimated cost of a job.

    If the job has required_credits set, use that.
    Otherwise, return a default cost of 1.0 credit.
    """
    if job.required_credits is not None:
        return job.required_credits
    return Decimal("1.0")
