from __future__ import annotations

import logging
import traceback
import uuid
from datetime import datetime, timedelta, timezone

from beartype import beartype
from sqlalchemy import update

from app.config import settings
from app.database import async_session_factory
from app.models.job import Job, JobStatus
from app.processors.base import BaseProcessor, ProcessorResult
from app.processors.registry import PROCESSOR_MAP
from app.services.credits import deduct_credits

logger = logging.getLogger(__name__)


@beartype
def _get_next_retry_at(retry_count: int) -> datetime | None:
    """Calculate the next retry timestamp based on exponential backoff intervals.

    Args:
        retry_count: The current retry attempt number (0-based after increment).

    Returns:
        The datetime for the next retry, or None if retries are exhausted.
    """
    intervals = settings.retry_intervals
    if retry_count >= len(intervals):
        return None
    delay = intervals[retry_count]
    return datetime.now(timezone.utc) + timedelta(seconds=delay)


@beartype
async def _create_next_jobs(result: ProcessorResult, parent_job: Job) -> None:
    """Create follow-up pipeline jobs from a processor result.

    Args:
        result: The processor result potentially containing next_jobs.
        parent_job: The parent job that spawned these follow-ups.
    """
    if not result.next_jobs:
        return

    async with async_session_factory() as session:
        async with session.begin():
            for job_create in result.next_jobs:
                new_job = Job(
                    id=str(uuid.uuid4()),
                    type=job_create.type,
                    status=JobStatus.QUEUED.value,
                    user_id=job_create.user_id,
                    pipeline_id=job_create.pipeline_id or parent_job.pipeline_id,
                    input_data=job_create.input_data,
                    dependent_on_jobs=job_create.dependent_on_jobs,
                    required_credits=job_create.required_credits,
                )
                session.add(new_job)
                logger.info(
                    "Created pipeline job %s (type=%s) from parent %s",
                    new_job.id,
                    new_job.type,
                    parent_job.id,
                )


@beartype
async def _handle_success(job: Job, result: ProcessorResult) -> None:
    """Handle successful job completion: update status, deduct credits, create next jobs.

    Args:
        job: The completed job.
        result: The processor result.
    """
    async with async_session_factory() as session:
        async with session.begin():
            await session.execute(
                update(Job)
                .where(Job.id == job.id)
                .values(
                    status=JobStatus.COMPLETED.value,
                    result_data=result.result_data,
                    completed_at=datetime.now(timezone.utc),
                )
            )

    # Deduct credits for the work done
    if result.credits_used > 0:
        await deduct_credits(
            user_id=job.user_id,
            amount=result.credits_used,
            job_id=job.id,
            description=f"Job {job.type} ({job.id})",
        )

    # Create follow-up pipeline jobs
    await _create_next_jobs(result, job)

    logger.info("Job %s completed successfully", job.id)


@beartype
async def _handle_failure(job: Job, error: Exception) -> None:
    """Handle job failure: retry with backoff or mark as permanently FAILED.

    Args:
        job: The failed job.
        error: The exception that caused the failure.
    """
    new_retry_count = job.retry_count + 1
    error_msg = f"{type(error).__name__}: {error}\n{traceback.format_exc()}"

    next_retry = _get_next_retry_at(new_retry_count)

    if next_retry is not None:
        # Retries remaining: put back in queue with delay
        async with async_session_factory() as session:
            async with session.begin():
                await session.execute(
                    update(Job)
                    .where(Job.id == job.id)
                    .values(
                        status=JobStatus.QUEUED.value,
                        retry_count=new_retry_count,
                        next_retry_at=next_retry,
                        error_message=error_msg,
                    )
                )
        logger.warning(
            "Job %s failed (attempt %d/%d), retrying at %s: %s",
            job.id,
            new_retry_count,
            settings.max_retries,
            next_retry.isoformat(),
            error,
        )
    else:
        # Retries exhausted: mark as FAILED
        async with async_session_factory() as session:
            async with session.begin():
                await session.execute(
                    update(Job)
                    .where(Job.id == job.id)
                    .values(
                        status=JobStatus.FAILED.value,
                        retry_count=new_retry_count,
                        error_message=error_msg,
                    )
                )
        logger.error(
            "Job %s permanently FAILED after %d retries: %s",
            job.id,
            new_retry_count,
            error,
        )


@beartype
async def execute_job(job: Job) -> None:
    """Execute a single job by dispatching it to the appropriate processor.

    Flow:
    1. Look up processor by job.type in PROCESSOR_MAP
    2. Call processor.process(job)
    3. On success: write result, deduct credits, create pipeline follow-ups
    4. On error: retry with backoff or mark FAILED

    Args:
        job: The job to execute (already marked as IN_PROGRESS).
    """
    processor_cls = PROCESSOR_MAP.get(job.type)

    if processor_cls is None:
        logger.error("No processor registered for job type '%s'", job.type)
        await _handle_failure(
            job,
            ValueError(f"Unknown job type: {job.type}"),
        )
        return

    processor: BaseProcessor = processor_cls()

    try:
        # Check if job was cancelled before starting
        if not job.is_active:
            logger.info("Job %s is no longer active, skipping", job.id)
            async with async_session_factory() as session:
                async with session.begin():
                    await session.execute(
                        update(Job)
                        .where(Job.id == job.id)
                        .values(status=JobStatus.CANCELLED.value)
                    )
            return

        result = await processor.process(job)
        await _handle_success(job, result)

    except Exception as exc:
        await _handle_failure(job, exc)
