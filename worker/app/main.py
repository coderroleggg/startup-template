# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false, reportUnknownArgumentType=false

from __future__ import annotations

import asyncio
import logging
import signal
import sys

from beartype import beartype

from app.config import settings
from app.database import close_pool, get_pool
from app.services.job_picker import pick_available_jobs
from app.services.job_executor import execute_job

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


@beartype
async def wait_for_schema() -> None:
    """Wait until the backend has applied the required database schema."""
    while True:
        try:
            pool = await get_pool()
            async with pool.acquire() as connection:
                is_ready = await connection.fetchval(
                    """
                    SELECT
                        to_regclass('public.users') IS NOT NULL
                        AND to_regclass('public.credits') IS NOT NULL
                        AND to_regclass('public.jobs') IS NOT NULL
                    """
                )
            if bool(is_ready):
                logger.info("Database schema is ready")
                return
        except Exception:
            logger.exception("Failed to check database schema readiness")

        logger.info("Waiting for backend SQL migrations to finish...")
        await asyncio.sleep(1)


@beartype
async def worker_loop() -> None:
    """Main worker loop that polls for jobs and dispatches them concurrently.

    The loop runs indefinitely, picking up QUEUED jobs and spawning asyncio
    tasks for each. It respects MAX_CONCURRENT_JOBS by only picking up
    enough jobs to fill remaining capacity.

    On shutdown (SIGINT/SIGTERM), the loop exits gracefully and waits
    for all running tasks to complete.
    """
    running_tasks: set[asyncio.Task[None]] = set()
    shutdown_event = asyncio.Event()

    def _signal_handler() -> None:
        logger.info("Shutdown signal received, finishing running jobs...")
        shutdown_event.set()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, _signal_handler)

    logger.info(
        "Worker started (poll_interval=%.2fs, max_concurrent=%d, max_retries=%d)",
        settings.job_processor_poll_interval,
        settings.max_concurrent_jobs,
        settings.max_retries,
    )
    await wait_for_schema()

    while not shutdown_event.is_set():
        # Clean up completed tasks
        done_tasks = {t for t in running_tasks if t.done()}
        for t in done_tasks:
            # Surface any unexpected exceptions from tasks
            if t.exception() is not None:
                logger.error("Task raised unexpected error: %s", t.exception())
        running_tasks -= done_tasks

        # Calculate available capacity
        available_slots = settings.max_concurrent_jobs - len(running_tasks)

        if available_slots > 0:
            try:
                jobs = await pick_available_jobs(limit=available_slots)
            except Exception:
                logger.exception("Error picking jobs")
                jobs = []

            for job in jobs:
                task = asyncio.create_task(execute_job(job))
                running_tasks.add(task)
                logger.info(
                    "Dispatched job %s (type=%s, user=%d)",
                    job.id,
                    job.type,
                    job.user_id,
                )

        # Wait before next poll, but allow shutdown to interrupt
        try:
            await asyncio.wait_for(
                shutdown_event.wait(),
                timeout=settings.job_processor_poll_interval,
            )
        except asyncio.TimeoutError:
            pass

    # Graceful shutdown: wait for all running tasks to finish
    if running_tasks:
        logger.info("Waiting for %d running job(s) to finish...", len(running_tasks))
        await asyncio.gather(*running_tasks, return_exceptions=True)

    await close_pool()
    logger.info("Worker shut down cleanly")


@beartype
def main() -> None:
    """Entry point for the worker process."""
    logger.info("Starting async worker...")
    try:
        asyncio.run(worker_loop())
    except KeyboardInterrupt:
        logger.info("Worker interrupted")
        sys.exit(0)


if __name__ == "__main__":
    main()
