from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel


class PaymentPackage(BaseModel):
    """Schema for a payment package."""

    id: str
    credits: Decimal
    price_rub: Decimal
    price_usd: Decimal


class GenerateLinkRequest(BaseModel):
    """Schema for generating a payment link."""

    package_id: str
    currency: str  # "RUB" or "USD"


class GenerateLinkResponse(BaseModel):
    """Schema for payment link response."""

    confirmation_url: str
    payment_provider: str  # "yookassa" or "lemonsqueezy"
