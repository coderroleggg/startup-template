from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Index, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(AsyncAttrs, DeclarativeBase):
    """Declarative base for all ORM models."""

    pass


class JobStatus(str, enum.Enum):
    """Possible states of a job."""

    QUEUED = "queued"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Job(Base):
    """Job model representing an async task in the processing queue.

    Matches the schema defined in the jobs rule:
    - id: unique job identifier (UUID string)
    - type: determines which processor handles this job
    - status: current lifecycle state
    - user_id: owner of the job
    - pipeline_id: groups related multi-stage jobs
    - input_data: processor input (JSONB)
    - result_data: processor output on completion (JSONB)
    - error_message: last error if failed
    - dependent_on_jobs: JSON array of job IDs that must complete first
    - retry_count / next_retry_at: retry tracking
    - is_active: soft cancellation flag
    - required_credits: estimated cost for pre-check
    """

    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    type: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(
        String(50), nullable=False, default=JobStatus.QUEUED.value
    )
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    pipeline_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    input_data: Mapped[dict] = mapped_column(JSONB, nullable=False)  # type: ignore[type-arg]
    result_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # type: ignore[type-arg]
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    dependent_on_jobs: Mapped[list | None] = mapped_column(JSONB, nullable=True)  # type: ignore[type-arg]

    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    next_retry_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    required_credits: Mapped[float | None] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    __table_args__ = (
        Index("idx_jobs_status", "status"),
        Index("idx_jobs_user_id", "user_id"),
        Index("idx_jobs_pipeline_id", "pipeline_id"),
        Index("idx_jobs_next_retry_at", "next_retry_at"),
    )
