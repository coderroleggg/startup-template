from __future__ import annotations

import datetime
from decimal import Decimal
from urllib.parse import urlencode

from beartype import beartype
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.config import settings
from app.dependencies import CurrentUser, DbSession
from app.models.user import User, UserToken
from app.schemas.user import GoogleCallbackRequest, RefreshTokenRequest, Token, UserResponse
from app.services.auth import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    exchange_google_code,
    get_access_token_expiry,
    get_refresh_token_expiry,
)
from app.services.credits import create_credit, get_user_total_credits, user_has_credits

router = APIRouter(prefix="/auth", tags=["auth"])

INITIAL_CREDITS = Decimal("0.5")


@router.get("/google/login")
@beartype
async def google_login() -> dict[str, str]:
    """Return Google OAuth authorization URL."""
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "select_account",
    }
    auth_url = f"https://accounts.google.com/o/oauth2/auth?{urlencode(params)}"
    return {"auth_url": auth_url}


@router.get("/google/callback")
@beartype
async def google_callback_redirect(code: str, state: str | None = None) -> RedirectResponse:
    """Receive callback from Google and redirect to frontend with the code."""
    redirect_params = {"code": code}
    if state is not None:
        redirect_params["state"] = state
    redirect_url = f"{settings.frontend_url}/auth/google/callback?{urlencode(redirect_params)}"
    return RedirectResponse(url=redirect_url)


@router.post("/google/callback", response_model=Token)
@beartype
async def google_callback_exchange(data: GoogleCallbackRequest, db: DbSession) -> Token:
    """Exchange Google OAuth code for JWT tokens.

    Upserts the user (creates if new, updates name/picture/google_id if existing).
    Grants 0.5 REGULAR credits to new users.
    """
    try:
        google_user = await exchange_google_code(data.code)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to exchange Google authorization code",
        )

    email = google_user["email"]
    name = google_user["name"]
    picture = google_user["picture"]
    google_id = google_user["id"]

    # Upsert: INSERT ... ON CONFLICT (email) DO UPDATE
    stmt = (
        pg_insert(User)
        .values(
            email=email,
            name=name,
            profile_picture=picture,
            google_id=google_id,
            is_active=True,
        )
        .on_conflict_do_update(
            index_elements=[User.email],
            set_={
                "name": name,
                "profile_picture": picture,
                "google_id": google_id,
                "updated_at": datetime.datetime.now(datetime.UTC),
            },
        )
        .returning(User.id, User.email, User.is_active)
    )

    result = await db.execute(stmt)
    row = result.one()
    user_id: int = row.id
    user_email: str = row.email

    # Grant initial credits if this is a brand-new user (no existing credits)
    has_credits = await user_has_credits(db, user_id)
    if not has_credits:
        await create_credit(
            db,
            user_id=user_id,
            amount=INITIAL_CREDITS,
            credit_type="REGULAR",
            description="Welcome bonus - initial credits",
        )

    # Create token pair
    access_token = create_access_token(data={"sub": user_email})
    refresh_token = create_refresh_token(email=user_email)

    # Store tokens in DB
    user_token = UserToken(
        user_id=user_id,
        access_token=access_token,
        expires_at=get_access_token_expiry(),
        refresh_token=refresh_token,
        refresh_token_expires_at=get_refresh_token_expiry(),
    )
    db.add(user_token)
    await db.flush()

    return Token(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh", response_model=Token)
@beartype
async def refresh_tokens(data: RefreshTokenRequest, db: DbSession) -> Token:
    """Refresh an expired access token using a valid refresh token."""
    # Decode and validate the refresh JWT
    payload = decode_access_token(data.refresh_token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    token_type = payload.get("type")
    if token_type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    email = payload.get("sub")
    if email is None or not isinstance(email, str):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token payload",
        )

    # Check the refresh token exists in DB and is not expired
    result = await db.execute(
        select(UserToken).where(UserToken.refresh_token == data.refresh_token)
    )
    token_row = result.scalars().first()

    if token_row is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found",
        )

    if token_row.refresh_token_expires_at < datetime.datetime.now(datetime.UTC):
        # Clean up expired token
        await db.delete(token_row)
        await db.flush()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired",
        )

    # Generate new token pair
    new_access_token = create_access_token(data={"sub": email})
    new_refresh_token = create_refresh_token(email=email)

    # Update the existing token row
    token_row.access_token = new_access_token
    token_row.expires_at = get_access_token_expiry()
    token_row.refresh_token = new_refresh_token
    token_row.refresh_token_expires_at = get_refresh_token_expiry()
    await db.flush()

    return Token(access_token=new_access_token, refresh_token=new_refresh_token)


@router.get("/me", response_model=UserResponse)
@beartype
async def get_me(current_user: CurrentUser, db: DbSession) -> UserResponse:
    """Return the current user's profile with available credits."""
    available_credits = await get_user_total_credits(db, current_user.id)

    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        profile_picture=current_user.profile_picture,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        available_credits=available_credits,
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
@beartype
async def logout(
    current_user: CurrentUser,
    db: DbSession,
) -> None:
    """Revoke all tokens for the current user."""
    result = await db.execute(
        select(UserToken).where(UserToken.user_id == current_user.id)
    )
    tokens = result.scalars().all()
    for token in tokens:
        await db.delete(token)
    await db.flush()
