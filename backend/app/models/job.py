from __future__ import annotations

import datetime
from decimal import Decimal
from dataclasses import dataclass
from typing import cast

from beartype import beartype


@dataclass
class Job:
    """Async job DTO."""

    id: str
    type: str
    status: str
    user_id: int
    pipeline_id: str | None
    input_data: dict[str, object]
    result_data: dict[str, object] | None
    error_message: str | None
    dependent_on_jobs: list[str] | None
    retry_count: int
    next_retry_at: datetime.datetime | None
    required_credits: Decimal | None
    is_active: bool
    created_at: datetime.datetime
    updated_at: datetime.datetime
    completed_at: datetime.datetime | None


@beartype
def job_from_row(row: object) -> Job:
    """Map a database row to a job DTO."""
    record = cast(dict[str, object], row)
    return Job(
        id=cast(str, record["id"]),
        type=cast(str, record["type"]),
        status=cast(str, record["status"]),
        user_id=cast(int, record["user_id"]),
        pipeline_id=cast(str | None, record["pipeline_id"]),
        input_data=cast(dict[str, object], record["input_data"]),
        result_data=cast(dict[str, object] | None, record["result_data"]),
        error_message=cast(str | None, record["error_message"]),
        dependent_on_jobs=cast(list[str] | None, record["dependent_on_jobs"]),
        retry_count=cast(int, record["retry_count"]),
        next_retry_at=cast(datetime.datetime | None, record["next_retry_at"]),
        required_credits=cast(Decimal | None, record["required_credits"]),
        is_active=cast(bool, record["is_active"]),
        created_at=cast(datetime.datetime, record["created_at"]),
        updated_at=cast(datetime.datetime, record["updated_at"]),
        completed_at=cast(datetime.datetime | None, record["completed_at"]),
    )
