# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false, reportUnknownArgumentType=false

from __future__ import annotations

import logging

from beartype import beartype

from app.database import get_pool
from app.models.job import Job, JobStatus, job_from_row

logger = logging.getLogger(__name__)

PICK_JOB_IDS_QUERY = """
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
    LIMIT $1
"""

SELECT_JOBS_BY_IDS_QUERY = """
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
        is_active,
        required_credits,
        created_at,
        updated_at,
        completed_at
    FROM jobs
    WHERE id = ANY($1::VARCHAR[])
"""


@beartype
async def pick_available_jobs(limit: int) -> list[Job]:
    """Pick queued jobs and mark them as in progress."""
    if limit <= 0:
        return []

    pool = await get_pool()
    async with pool.acquire() as connection:
        async with connection.transaction():
            id_rows = await connection.fetch(PICK_JOB_IDS_QUERY, limit)
            job_ids = [str(row["id"]) for row in id_rows]
            if not job_ids:
                return []

            await connection.execute(
                """
                UPDATE jobs
                SET
                    status = $2,
                    updated_at = NOW()
                WHERE id = ANY($1::VARCHAR[])
                """,
                job_ids,
                JobStatus.IN_PROGRESS.value,
            )

            rows = await connection.fetch(SELECT_JOBS_BY_IDS_QUERY, job_ids)

    rows_by_id = {str(row["id"]): row for row in rows}
    picked_jobs = [job_from_row(rows_by_id[job_id]) for job_id in job_ids]
    logger.info("Picked %d job(s): %s", len(picked_jobs), job_ids)
    return picked_jobs
