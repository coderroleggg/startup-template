from __future__ import annotations

import datetime
from decimal import Decimal

from pydantic import BaseModel


class CreditResponse(BaseModel):
    """Schema for a single credit transaction."""

    id: int
    user_id: int
    amount: Decimal
    type: str
    description: str
    job_id: str | None = None
    transaction_id: str | None = None
    created_at: datetime.datetime
    updated_at: datetime.datetime

    model_config = {"from_attributes": True}


class CreditListResponse(BaseModel):
    """Schema for paginated credit list."""

    items: list[CreditResponse]
    total: int
    page: int
    per_page: int
