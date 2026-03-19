from __future__ import annotations

import datetime
from decimal import Decimal
from urllib.parse import urlencode

from beartype import beartype
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import RedirectResponse

from app.config import settings
from app.dependencies import CurrentUser, DbSessionDep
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
from app.services.users import (
    create_user_token,
    delete_user_token_by_id,
    delete_user_tokens_by_user_id,
    get_user_token_by_refresh_token,
    update_user_token_pair,
    upsert_google_user,
)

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
async def google_callback_exchange(data: GoogleCallbackRequest, db: DbSessionDep) -> Token:
    """Exchange Google OAuth code for JWT tokens."""
    try:
        google_user = await exchange_google_code(data.code)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to exchange Google authorization code",
        ) from exc

    user = await upsert_google_user(
        db,
        email=google_user["email"],
        name=google_user["name"],
        profile_picture=google_user["picture"],
        google_id=google_user["id"],
    )

    if not await user_has_credits(db, user.id):
        await create_credit(
            db,
            user_id=user.id,
            amount=INITIAL_CREDITS,
            credit_type="REGULAR",
            description="Welcome bonus - initial credits",
        )

    access_token = create_access_token(data={"sub": user.email})
    refresh_token = create_refresh_token(email=user.email)

    await create_user_token(
        db,
        user_id=user.id,
        access_token=access_token,
        expires_at=get_access_token_expiry(),
        refresh_token=refresh_token,
        refresh_token_expires_at=get_refresh_token_expiry(),
    )

    return Token(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh", response_model=Token)
@beartype
async def refresh_tokens(data: RefreshTokenRequest, db: DbSessionDep) -> Token:
    """Refresh an expired access token using a valid refresh token."""
    payload = decode_access_token(data.refresh_token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    if payload.get("type") != "refresh":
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

    token_row = await get_user_token_by_refresh_token(db, data.refresh_token)
    if token_row is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found",
        )

    if token_row.refresh_token_expires_at < datetime.datetime.now(datetime.UTC):
        await delete_user_token_by_id(db, token_row.id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired",
        )

    new_access_token = create_access_token(data={"sub": email})
    new_refresh_token = create_refresh_token(email=email)

    await update_user_token_pair(
        db,
        token_id=token_row.id,
        access_token=new_access_token,
        expires_at=get_access_token_expiry(),
        refresh_token=new_refresh_token,
        refresh_token_expires_at=get_refresh_token_expiry(),
    )

    return Token(access_token=new_access_token, refresh_token=new_refresh_token)


@router.get("/me", response_model=UserResponse)
@beartype
async def get_me(current_user: CurrentUser, db: DbSessionDep) -> UserResponse:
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
async def logout(current_user: CurrentUser, db: DbSessionDep) -> None:
    """Revoke all tokens for the current user."""
    await delete_user_tokens_by_user_id(db, current_user.id)
