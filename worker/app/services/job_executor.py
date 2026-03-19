# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false, reportUnknownArgumentType=false

from __future__ import annotations

import logging
import traceback
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from beartype import beartype

from app.config import settings
from app.database import get_pool
from app.models.job import Job, JobStatus
from app.processors.base import BaseProcessor, ProcessorResult
from app.processors.registry import PROCESSOR_MAP

logger = logging.getLogger(__name__)


@beartype
def _get_next_retry_at(retry_count: int) -> datetime | None:
    """Calculate the next retry timestamp based on configured intervals."""
    intervals = settings.retry_intervals
    if retry_count >= len(intervals):
        return None
    delay = intervals[retry_count]
    return datetime.now(timezone.utc) + timedelta(seconds=delay)


@beartype
async def _create_next_jobs(result: ProcessorResult, parent_job: Job) -> None:
    """Create follow-up pipeline jobs from a processor result."""
    if not result.next_jobs:
        return

    pool = await get_pool()
    async with pool.acquire() as connection:
        async with connection.transaction():
            for job_create in result.next_jobs:
                await connection.execute(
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
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, TRUE)
                    """,
                    str(uuid.uuid4()),
                    job_create.type,
                    JobStatus.QUEUED.value,
                    job_create.user_id,
                    job_create.pipeline_id or parent_job.pipeline_id,
                    job_create.input_data,
                    job_create.dependent_on_jobs,
                    job_create.required_credits,
                )


@beartype
async def _handle_success(job: Job, result: ProcessorResult) -> None:
    """Mark a job as completed and create follow-up jobs."""
    pool = await get_pool()
    async with pool.acquire() as connection:
        await connection.execute(
            """
            UPDATE jobs
            SET
                status = $2,
                result_data = $3,
                completed_at = $4,
                updated_at = $4
            WHERE id = $1
            """,
            job.id,
            JobStatus.COMPLETED.value,
            result.result_data,
            datetime.now(timezone.utc),
        )

    await _create_next_jobs(result, job)

    if result.credits_used > Decimal("0"):
        logger.info(
            "Job %s reported %s credits used, no extra charge applied because credits are reserved on job creation",
            job.id,
            result.credits_used,
        )

    logger.info("Job %s completed successfully", job.id)


@beartype
async def _handle_failure(job: Job, error: Exception) -> None:
    """Retry or permanently fail a job after an exception."""
    new_retry_count = job.retry_count + 1
    error_msg = f"{type(error).__name__}: {error}\n{traceback.format_exc()}"
    next_retry = _get_next_retry_at(new_retry_count)

    pool = await get_pool()
    async with pool.acquire() as connection:
        if next_retry is not None:
            await connection.execute(
                """
                UPDATE jobs
                SET
                    status = $2,
                    retry_count = $3,
                    next_retry_at = $4,
                    error_message = $5,
                    updated_at = NOW()
                WHERE id = $1
                """,
                job.id,
                JobStatus.QUEUED.value,
                new_retry_count,
                next_retry,
                error_msg,
            )
            logger.warning(
                "Job %s failed (attempt %d/%d), retrying at %s: %s",
                job.id,
                new_retry_count,
                settings.max_retries,
                next_retry.isoformat(),
                error,
            )
            return

        await connection.execute(
            """
            UPDATE jobs
            SET
                status = $2,
                retry_count = $3,
                error_message = $4,
                updated_at = NOW()
            WHERE id = $1
            """,
            job.id,
            JobStatus.FAILED.value,
            new_retry_count,
            error_msg,
        )

    logger.error(
        "Job %s permanently FAILED after %d retries: %s",
        job.id,
        new_retry_count,
        error,
    )


@beartype
async def execute_job(job: Job) -> None:
    """Execute a single job by dispatching it to the appropriate processor."""
    processor_cls = PROCESSOR_MAP.get(job.type)
    if processor_cls is None:
        logger.error("No processor registered for job type '%s'", job.type)
        await _handle_failure(job, ValueError(f"Unknown job type: {job.type}"))
        return

    processor: BaseProcessor = processor_cls()

    try:
        if not job.is_active:
            pool = await get_pool()
            async with pool.acquire() as connection:
                await connection.execute(
                    """
                    UPDATE jobs
                    SET
                        status = $2,
                        updated_at = NOW()
                    WHERE id = $1
                    """,
                    job.id,
                    JobStatus.CANCELLED.value,
                )
            logger.info("Job %s is no longer active, marked as cancelled", job.id)
            return

        result = await processor.process(job)
        await _handle_success(job, result)

    except Exception as exc:
        await _handle_failure(job, exc)
