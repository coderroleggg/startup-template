from __future__ import annotations

import asyncio
from decimal import Decimal

from beartype import beartype

from app.models.job import Job
from app.processors.base import BaseProcessor, ProcessorResult


class ExampleProcessor(BaseProcessor):
    """Demo processor that simulates work.

    Job type: "example_task"
    Cost: 0.1 credits
    Behavior: sleeps for 2 seconds, then returns input echoed back as result.
    """

    @beartype
    async def process(self, job: Job) -> ProcessorResult:
        """Simulate processing by sleeping and echoing input data back."""
        await asyncio.sleep(2)

        result_data: dict[str, object] = {
            "status": "processed",
            "echo": job.input_data,
            "message": f"Example job {job.id} completed successfully",
        }

        return ProcessorResult(
            result_data=result_data,
            credits_used=Decimal("0.1"),
            next_jobs=None,
        )
