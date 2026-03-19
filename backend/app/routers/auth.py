from __future__ import annotations

from decimal import Decimal

from beartype import beartype
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.dependencies import CurrentUser, DbSession
from app.models.user import User
from app.schemas.user import Token, UserRegister, UserLogin, UserResponse
from app.services.auth import create_access_token, hash_password, verify_password
from app.services.credits import create_credit, get_user_total_credits, user_has_credits

router = APIRouter(prefix="/auth", tags=["auth"])

INITIAL_CREDITS = Decimal("0.5")


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@beartype
async def register(data: UserRegister, db: DbSession) -> UserResponse:
    """Register a new user with email and password.

    Grants 0.5 REGULAR credits on signup.
    """
    # Check if email already exists
    result = await db.execute(select(User).where(User.email == data.email))
    existing_user = result.scalars().first()
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    # Create user
    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)

    # Grant initial credits (check no existing credits for safety)
    has_credits = await user_has_credits(db, user.id)
    if not has_credits:
        await create_credit(
            db,
            user_id=user.id,
            amount=INITIAL_CREDITS,
            credit_type="REGULAR",
            description="Welcome bonus - initial credits",
        )

    available_credits = await get_user_total_credits(db, user.id)

    return UserResponse(
        id=user.id,
        email=user.email,
        is_active=user.is_active,
        created_at=user.created_at,
        available_credits=available_credits,
    )


@router.post("/login", response_model=Token)
@beartype
async def login(data: UserLogin, db: DbSession) -> Token:
    """Authenticate user and return a JWT access token."""
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalars().first()

    if user is None or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated",
        )

    access_token = create_access_token(data={"sub": str(user.id)})
    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
@beartype
async def get_me(current_user: CurrentUser, db: DbSession) -> UserResponse:
    """Return the current user's profile with available credits."""
    available_credits = await get_user_total_credits(db, current_user.id)

    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        available_credits=available_credits,
    )
