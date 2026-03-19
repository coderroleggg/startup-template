from __future__ import annotations

import enum


class CreditType(str, enum.Enum):
    """Types of credit transactions."""

    REGULAR = "REGULAR"
    BONUS = "BONUS"
    PURCHASED = "PURCHASED"
    JOB = "JOB"
    REFUND = "REFUND"
