from __future__ import annotations

import datetime
from dataclasses import dataclass
from decimal import Decimal
from typing import cast

from beartype import beartype


@dataclass
class Credit:
    """Credit ledger DTO."""

    id: int
    user_id: int
    amount: Decimal
    type: str
    description: str
    job_id: str | None
    transaction_id: str | None
    created_at: datetime.datetime
    updated_at: datetime.datetime


@beartype
def credit_from_row(row: object) -> Credit:
    """Map a database row to a credit DTO."""
    record = cast(dict[str, object], row)
    return Credit(
        id=cast(int, record["id"]),
        user_id=cast(int, record["user_id"]),
        amount=cast(Decimal, record["amount"]),
        type=cast(str, record["type"]),
        description=cast(str, record["description"]),
        job_id=cast(str | None, record["job_id"]),
        transaction_id=cast(str | None, record["transaction_id"]),
        created_at=cast(datetime.datetime, record["created_at"]),
        updated_at=cast(datetime.datetime, record["updated_at"]),
    )
