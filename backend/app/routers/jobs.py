from __future__ import annotations

from decimal import Decimal

from beartype import beartype
from fastapi import APIRouter, HTTPException, Query, status

from app.dependencies import CurrentUser, DbSessionDep
from app.schemas.job import (
    CostEstimateResponse,
    JobCreate,
    JobListResponse,
    JobResponse,
)
from app.services.credits import create_credit, get_user_total_credits
from app.services.jobs import (
    cancel_job,
    create_job,
    estimate_job_cost,
    get_job,
    get_user_jobs,
)
from app.services.users import lock_user

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
@beartype
async def create_new_job(
    data: JobCreate,
    current_user: CurrentUser,
    db: DbSessionDep,
) -> JobResponse:
    """Create a new job after verifying the user has sufficient credits.

    Pre-checks balance and deducts credits before queueing the job.
    """
    required = data.required_credits if data.required_credits is not None else Decimal("1.0")

    # Pre-execution balance check
    await lock_user(db, current_user.id)
    balance = await get_user_total_credits(db, current_user.id)
    if balance < required:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail={
                "message": "Insufficient credits",
                "required": str(required),
                "available": str(balance),
            },
        )

    # Create the job
    job = await create_job(
        db,
        user_id=current_user.id,
        job_type=data.type,
        input_data=data.input_data,
        pipeline_id=data.pipeline_id,
        dependent_on_jobs=data.dependent_on_jobs,
        required_credits=required,
    )

    # Deduct credits
    await create_credit(
        db,
        user_id=current_user.id,
        amount=-required,
        credit_type="JOB",
        description=f"Job execution: {data.type}",
        job_id=job.id,
    )

    return JobResponse.model_validate(job)


@router.get("", response_model=JobListResponse)
@beartype
async def list_jobs(
    current_user: CurrentUser,
    db: DbSessionDep,
    page: int = Query(default=1, ge=1, description="Page number"),
    per_page: int = Query(default=20, ge=1, le=100, description="Items per page"),
) -> JobListResponse:
    """Return paginated list of the current user's jobs."""
    items, total = await get_user_jobs(
        db,
        current_user.id,
        page=page,
        per_page=per_page,
    )

    return JobListResponse(
        items=[JobResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/{job_id}", response_model=JobResponse)
@beartype
async def get_job_detail(
    job_id: str,
    current_user: CurrentUser,
    db: DbSessionDep,
) -> JobResponse:
    """Return a single job by ID (must belong to the current user)."""
    job = await get_job(db, job_id)
    if job is None or job.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )
    return JobResponse.model_validate(job)


@router.post("/{job_id}/cancel", response_model=JobResponse)
@beartype
async def cancel_user_job(
    job_id: str,
    current_user: CurrentUser,
    db: DbSessionDep,
) -> JobResponse:
    """Cancel a job by setting is_active=False."""
    job = await get_job(db, job_id)
    if job is None or job.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )

    if job.status in ("completed", "failed", "cancelled"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel a job with status '{job.status}'",
        )

    job = await cancel_job(db, job.id)
    return JobResponse.model_validate(job)


@router.post("/{job_id}/cost-estimate", response_model=CostEstimateResponse)
@beartype
async def get_cost_estimate(
    job_id: str,
    current_user: CurrentUser,
    db: DbSessionDep,
) -> CostEstimateResponse:
    """Return the estimated cost of a job and whether the user can afford it."""
    job = await get_job(db, job_id)
    if job is None or job.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )

    estimated = await estimate_job_cost(job)
    available = await get_user_total_credits(db, current_user.id)

    return CostEstimateResponse(
        job_id=job.id,
        estimated_credits=estimated,
        available_credits=available,
        can_afford=available >= estimated,
    )
