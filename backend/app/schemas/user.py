from __future__ import annotations

import datetime
from decimal import Decimal

from pydantic import BaseModel, EmailStr


class UserRegister(BaseModel):
    """Schema for user registration."""

    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """Schema for user login."""

    email: EmailStr
    password: str


class Token(BaseModel):
    """Schema for JWT token response."""

    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """Schema for user profile response."""

    id: int
    email: str
    is_active: bool
    created_at: datetime.datetime
    available_credits: Decimal

    model_config = {"from_attributes": True}
