from __future__ import annotations

import datetime
import uuid
from decimal import Decimal

from beartype import beartype
from typing import cast

from app.database import DbSession
from app.models.job import Job, job_from_row


@beartype
async def create_job(
    db: DbSession,
    *,
    user_id: int,
    job_type: str,
    input_data: dict[str, object],
    pipeline_id: str | None = None,
    dependent_on_jobs: list[str] | None = None,
    required_credits: Decimal | None = None,
) -> Job:
    """Create a new queued job."""
    row = await db.fetchrow(
        """
        INSERT INTO jobs (
            id,
            type,
            status,
            user_id,
            pipeline_id,
            input_data,
            dependent_on_jobs,
            required_credits,
            is_active
        )
        VALUES ($1, $2, 'queued', $3, $4, $5, $6, $7, TRUE)
        RETURNING
            id,
            type,
            status,
            user_id,
            pipeline_id,
            input_data,
            result_data,
            error_message,
            dependent_on_jobs,
            retry_count,
            next_retry_at,
            required_credits,
            is_active,
            created_at,
            updated_at,
            completed_at
        """,
        str(uuid.uuid4()),
        job_type,
        user_id,
        pipeline_id,
        input_data,
        dependent_on_jobs,
        required_credits,
    )
    if row is None:
        raise RuntimeError("Failed to create job")
    return job_from_row(row)


@beartype
async def get_job(db: DbSession, job_id: str) -> Job | None:
    """Fetch a single job by ID."""
    row = await db.fetchrow(
        """
        SELECT
            id,
            type,
            status,
            user_id,
            pipeline_id,
            input_data,
            result_data,
            error_message,
            dependent_on_jobs,
            retry_count,
            next_retry_at,
            required_credits,
            is_active,
            created_at,
            updated_at,
            completed_at
        FROM jobs
        WHERE id = $1
        """,
        job_id,
    )
    if row is None:
        return None
    return job_from_row(row)


@beartype
async def get_user_jobs(
    db: DbSession,
    user_id: int,
    *,
    page: int = 1,
    per_page: int = 20,
) -> tuple[list[Job], int]:
    """Return paginated jobs for a user."""
    offset = (page - 1) * per_page
    rows = await db.fetch(
        """
        SELECT
            id,
            type,
            status,
            user_id,
            pipeline_id,
            input_data,
            result_data,
            error_message,
            dependent_on_jobs,
            retry_count,
            next_retry_at,
            required_credits,
            is_active,
            created_at,
            updated_at,
            completed_at
        FROM jobs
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
        FROM jobs
        WHERE user_id = $1
        """,
        user_id,
    )
    return [job_from_row(row) for row in rows], cast(int, total_value or 0)


@beartype
async def cancel_job(db: DbSession, job_id: str) -> Job:
    """Cancel a job by soft-disabling it."""
    row = await db.fetchrow(
        """
        UPDATE jobs
        SET
            is_active = FALSE,
            status = 'cancelled',
            updated_at = $2
        WHERE id = $1
        RETURNING
            id,
            type,
            status,
            user_id,
            pipeline_id,
            input_data,
            result_data,
            error_message,
            dependent_on_jobs,
            retry_count,
            next_retry_at,
            required_credits,
            is_active,
            created_at,
            updated_at,
            completed_at
        """,
        job_id,
        datetime.datetime.now(datetime.UTC),
    )
    if row is None:
        raise RuntimeError("Failed to cancel job")
    return job_from_row(row)


@beartype
async def estimate_job_cost(job: Job) -> Decimal:
    """Return the estimated cost of a job."""
    if job.required_credits is not None:
        return job.required_credits
    return Decimal("1.0")
