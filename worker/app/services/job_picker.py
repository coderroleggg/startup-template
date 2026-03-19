from __future__ import annotations

import logging

from beartype import beartype
from sqlalchemy import text, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session_factory
from app.models.job import Job, JobStatus

logger = logging.getLogger(__name__)

# Raw SQL for job picking with dependency resolution.
# This query finds QUEUED jobs that are active, past their retry delay,
# and whose dependencies (if any) are all COMPLETED.
PICK_JOBS_QUERY = text("""
    SELECT id
    FROM jobs
    WHERE status = 'queued'
      AND is_active = TRUE
      AND (next_retry_at IS NULL OR next_retry_at <= NOW())
      AND (
          dependent_on_jobs IS NULL
          OR NOT EXISTS (
              SELECT 1 FROM jsonb_array_elements_text(dependent_on_jobs) AS dep_id
              WHERE NOT EXISTS (
                  SELECT 1 FROM jobs d WHERE d.id = dep_id AND d.status = 'completed'
              )
          )
      )
    ORDER BY created_at ASC
    LIMIT :limit
""")


@beartype
async def pick_available_jobs(limit: int) -> list[Job]:
    """Pick up to `limit` queued jobs and atomically set them to IN_PROGRESS.

    The two-step approach (SELECT then UPDATE) is safe because this worker
    is the only consumer -- there are no race conditions with a single worker.

    Args:
        limit: Maximum number of jobs to pick.

    Returns:
        List of Job objects that have been transitioned to IN_PROGRESS.
    """
    if limit <= 0:
        return []

    picked_jobs: list[Job] = []

    async with async_session_factory() as session:
        async with session.begin():
            # Step 1: Find eligible job IDs
            result = await session.execute(PICK_JOBS_QUERY, {"limit": limit})
            job_ids = [row[0] for row in result.fetchall()]

            if not job_ids:
                return []

            # Step 2: Mark them as IN_PROGRESS
            await session.execute(
                update(Job)
                .where(Job.id.in_(job_ids))
                .values(status=JobStatus.IN_PROGRESS.value)
            )

        # Step 3: Re-fetch the full job objects after commit
        for job_id in job_ids:
            job = await session.get(Job, job_id)
            if job is not None:
                picked_jobs.append(job)

    logger.info("Picked %d job(s): %s", len(picked_jobs), job_ids)
    return picked_jobs
