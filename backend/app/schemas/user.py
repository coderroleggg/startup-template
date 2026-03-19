from __future__ import annotations

import datetime
from decimal import Decimal

from pydantic import BaseModel


class GoogleCallbackRequest(BaseModel):
    """Schema for exchanging Google OAuth code for tokens."""

    code: str


class RefreshTokenRequest(BaseModel):
    """Schema for refreshing an expired access token."""

    refresh_token: str


class Token(BaseModel):
    """Schema for JWT token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """Schema for user profile response."""

    id: int
    email: str
    name: str | None
    profile_picture: str | None
    is_active: bool
    created_at: datetime.datetime
    available_credits: Decimal

    model_config = {"from_attributes": True}
