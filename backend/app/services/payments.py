from __future__ import annotations

import base64
import uuid
from decimal import Decimal

from beartype import beartype
import httpx

from app.config import settings

PACKAGES: list[dict[str, str | Decimal]] = [
    {"id": "starter", "credits": Decimal("5"), "price_rub": Decimal("490"), "price_usd": Decimal("5")},
    {"id": "pro", "credits": Decimal("30"), "price_rub": Decimal("2490"), "price_usd": Decimal("25")},
    {"id": "business", "credits": Decimal("160"), "price_rub": Decimal("9990"), "price_usd": Decimal("99")},
]


@beartype
def get_package(package_id: str) -> dict[str, str | Decimal] | None:
    """Find a payment package by its ID."""
    for pkg in PACKAGES:
        if pkg["id"] == package_id:
            return pkg
    return None


@beartype
async def create_yookassa_payment(
    amount: Decimal,
    description: str,
    return_url: str = "https://localhost:3000/payment/success",
    metadata: dict[str, str] | None = None,
) -> dict[str, str]:
    """Create a YooKassa payment and return confirmation_url + payment_id.

    Uses YooKassa REST API v3.
    """
    idempotency_key = str(uuid.uuid4())
    auth_string = f"{settings.yookassa_shop_id}:{settings.yookassa_secret_key}"
    auth_b64 = base64.b64encode(auth_string.encode()).decode()

    payload = {
        "amount": {
            "value": str(amount),
            "currency": "RUB",
        },
        "confirmation": {
            "type": "redirect",
            "return_url": return_url,
        },
        "capture": True,
        "description": description,
        "metadata": metadata or {},
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.yookassa.ru/v3/payments",
            json=payload,
            headers={
                "Authorization": f"Basic {auth_b64}",
                "Idempotence-Key": idempotency_key,
                "Content-Type": "application/json",
            },
        )
        response.raise_for_status()
        data = response.json()

    confirmation_url: str = data["confirmation"]["confirmation_url"]
    payment_id: str = data["id"]
    return {"confirmation_url": confirmation_url, "payment_id": payment_id}


@beartype
async def create_lemonsqueezy_checkout(
    amount_usd: Decimal,
    description: str,
    email: str | None = None,
    name: str | None = None,
    metadata: dict[str, str] | None = None,
) -> dict[str, str]:
    """Create a LemonSqueezy checkout and return confirmation_url + checkout_id.

    Uses LemonSqueezy API v1.
    """
    payload = {
        "data": {
            "type": "checkouts",
            "attributes": {
                "custom_price": int(amount_usd * 100),  # cents
                "product_options": {
                    "name": description,
                    "description": description,
                },
                "checkout_data": {
                    "email": email,
                    "name": name,
                    "custom": metadata or {},
                },
            },
            "relationships": {
                "store": {
                    "data": {
                        "type": "stores",
                        "id": settings.lemonsqueezy_store_id,
                    }
                },
                "variant": {
                    "data": {
                        "type": "variants",
                        "id": settings.lemonsqueezy_variant_id,
                    }
                },
            },
        }
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.lemonsqueezy.com/v1/checkouts",
            json=payload,
            headers={
                "Authorization": f"Bearer {settings.lemonsqueezy_api_key}",
                "Content-Type": "application/vnd.api+json",
                "Accept": "application/vnd.api+json",
            },
        )
        response.raise_for_status()
        data = response.json()

    checkout_url: str = data["data"]["attributes"]["url"]
    checkout_id: str = data["data"]["id"]
    return {"confirmation_url": checkout_url, "checkout_id": checkout_id}


@beartype
async def verify_yookassa_payment(payment_id: str) -> dict[str, object]:
    """Fetch a YooKassa payment by ID to verify its status."""
    auth_string = f"{settings.yookassa_shop_id}:{settings.yookassa_secret_key}"
    auth_b64 = base64.b64encode(auth_string.encode()).decode()

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.yookassa.ru/v3/payments/{payment_id}",
            headers={
                "Authorization": f"Basic {auth_b64}",
                "Content-Type": "application/json",
            },
        )
        response.raise_for_status()
        data: dict[str, object] = response.json()
    return data
