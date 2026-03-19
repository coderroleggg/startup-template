from __future__ import annotations

import asyncio
import logging
import signal
import sys

from beartype import beartype

from app.config import settings
from app.database import dispose_engine
from app.services.job_picker import pick_available_jobs
from app.services.job_executor import execute_job

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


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

    await dispose_engine()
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
