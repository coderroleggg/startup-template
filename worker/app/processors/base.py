from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from beartype import beartype

from app.models.job import Job


@dataclass
class JobCreate:
    """Descriptor for a new job to be created as part of a pipeline continuation."""

    type: str
    user_id: int
    input_data: dict[str, object]
    pipeline_id: str | None = None
    dependent_on_jobs: list[str] | None = None
    required_credits: float | None = None


@dataclass
class ProcessorResult:
    """Result returned by a processor after successful job execution."""

    result_data: dict[str, object]
    credits_used: float
    next_jobs: list[JobCreate] | None = field(default=None)


class BaseProcessor(ABC):
    """Abstract base class for job processors.

    Each job type maps to a concrete subclass. Processors are stateless:
    all input comes from job.input_data, all output goes to ProcessorResult.
    """

    @abstractmethod
    @beartype
    async def process(self, job: Job) -> ProcessorResult:
        """Process a job and return the result.

        Args:
            job: The job to process, with input_data containing all necessary data.

        Returns:
            ProcessorResult with result_data, credits_used, and optional next_jobs.

        Raises:
            Exception: Any exception will be caught by the executor and trigger retry logic.
        """
        ...
