from __future__ import annotations

from beartype import beartype
from fastapi import APIRouter, Query

from app.dependencies import CurrentUser, DbSessionDep
from app.schemas.credit import CreditListResponse, CreditResponse
from app.services.credits import get_user_credits

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=CreditListResponse)
@beartype
async def list_transactions(
    current_user: CurrentUser,
    db: DbSessionDep,
    page: int = Query(default=1, ge=1, description="Page number"),
    per_page: int = Query(default=20, ge=1, le=100, description="Items per page"),
    credit_type: str | None = Query(
        default=None,
        description="Filter by credit type: REGULAR, BONUS, PURCHASED, JOB",
    ),
) -> CreditListResponse:
    """Return paginated credit history for the current user.

    Supports filtering by credit type.
    """
    items, total = await get_user_credits(
        db,
        current_user.id,
        page=page,
        per_page=per_page,
        credit_type=credit_type,
    )

    return CreditListResponse(
        items=[CreditResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        per_page=per_page,
    )
