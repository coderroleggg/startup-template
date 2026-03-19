from __future__ import annotations

import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel


class JobCreate(BaseModel):
    """Schema for creating a new job."""

    type: str
    input_data: dict[str, Any]
    pipeline_id: str | None = None
    dependent_on_jobs: list[str] | None = None
    required_credits: Decimal | None = None


class JobResponse(BaseModel):
    """Schema for job response."""

    id: str
    type: str
    status: str
    user_id: int
    pipeline_id: str | None = None
    input_data: dict[str, Any]
    result_data: dict[str, Any] | None = None
    error_message: str | None = None
    dependent_on_jobs: list[str] | None = None
    retry_count: int
    required_credits: Decimal | None = None
    is_active: bool
    created_at: datetime.datetime
    updated_at: datetime.datetime
    completed_at: datetime.datetime | None = None

    model_config = {"from_attributes": True}


class JobListResponse(BaseModel):
    """Schema for paginated job list."""

    items: list[JobResponse]
    total: int
    page: int
    per_page: int


class CostEstimateResponse(BaseModel):
    """Schema for cost estimate response."""

    job_id: str
    estimated_credits: Decimal
    available_credits: Decimal
    can_afford: bool
