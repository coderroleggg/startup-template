from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal

from beartype import beartype

from app.models.job import Job


@dataclass
class JobCreate:
    """Descriptor for a pipeline continuation job."""

    type: str
    user_id: int
    input_data: dict[str, object]
    pipeline_id: str | None = None
    dependent_on_jobs: list[str] | None = None
    required_credits: Decimal | None = None


@dataclass
class ProcessorResult:
    """Result returned by a processor after successful job execution."""

    result_data: dict[str, object]
    credits_used: Decimal
    next_jobs: list[JobCreate] | None = field(default=None)


class BaseProcessor(ABC):
    """Abstract base class for job processors."""

    @abstractmethod
    @beartype
    async def process(self, job: Job) -> ProcessorResult:
        """Process a job and return the result."""
        ...
