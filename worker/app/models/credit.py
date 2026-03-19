from __future__ import annotations

import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Index, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.job import Base


class CreditType(str, enum.Enum):
    """Types of credit transactions."""

    REGULAR = "REGULAR"
    BONUS = "BONUS"
    PURCHASED = "PURCHASED"
    JOB = "JOB"
    REFUND = "REFUND"


class Credit(Base):
    """Credit transaction ledger entry.

    Every balance change is a signed row:
    - positive amount = income (top-up, bonus)
    - negative amount = spend (job execution)

    The user's balance is always SUM(amount) over their rows.
    """

    __tablename__ = "credits"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 6), nullable=False
    )
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    job_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    transaction_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("idx_credits_user_id", "user_id"),
        Index("idx_credits_type", "type"),
        Index("idx_credits_job_id", "job_id"),
        Index("idx_credits_transaction_id", "transaction_id"),
    )
