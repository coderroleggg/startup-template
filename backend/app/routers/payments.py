from __future__ import annotations

import hashlib
import hmac
import json
from decimal import Decimal
from typing import cast

from beartype import beartype
from fastapi import APIRouter, HTTPException, Request, status

from app.config import settings
from app.dependencies import CurrentUser, DbSessionDep
from app.schemas.payment import GenerateLinkRequest, GenerateLinkResponse, PaymentPackage
from app.services.credits import check_transaction_exists, create_credit
from app.services.payments import (
    PACKAGES,
    create_lemonsqueezy_checkout,
    create_yookassa_payment,
    get_package,
    verify_yookassa_payment,
)

router = APIRouter(prefix="/payments", tags=["payments"])


@router.get("/packages", response_model=list[PaymentPackage])
@beartype
async def list_packages() -> list[PaymentPackage]:
    """Return all available payment packages."""
    return [
        PaymentPackage(
            id=str(pkg["id"]),
            credits=Decimal(str(pkg["credits"])),
            price_rub=Decimal(str(pkg["price_rub"])),
            price_usd=Decimal(str(pkg["price_usd"])),
        )
        for pkg in PACKAGES
    ]


@router.post("/generate-link", response_model=GenerateLinkResponse)
@beartype
async def generate_payment_link(
    data: GenerateLinkRequest,
    current_user: CurrentUser,
    db: DbSessionDep,  # noqa: ARG001
) -> GenerateLinkResponse:
    """Create a payment session based on currency.

    RUB -> YooKassa, USD -> LemonSqueezy.
    Returns a unified response with confirmation_url.
    """
    package = get_package(data.package_id)
    if package is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Package '{data.package_id}' not found",
        )

    currency = data.currency.upper()
    if currency not in ("RUB", "USD"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Currency must be RUB or USD",
        )

    metadata = {
        "user_id": str(current_user.id),
        "package_id": str(package["id"]),
        "credits": str(package["credits"]),
    }
    description = f"Purchase {package['credits']} credits ({package['id']} plan)"

    if currency == "RUB":
        result = await create_yookassa_payment(
            amount=Decimal(str(package["price_rub"])),
            description=description,
            metadata=metadata,
        )
        return GenerateLinkResponse(
            confirmation_url=result["confirmation_url"],
            payment_provider="yookassa",
        )
    else:
        result = await create_lemonsqueezy_checkout(
            amount_usd=Decimal(str(package["price_usd"])),
            description=description,
            email=current_user.email,
            name=current_user.name,
            metadata=metadata,
        )
        return GenerateLinkResponse(
            confirmation_url=result["confirmation_url"],
            payment_provider="lemonsqueezy",
        )


@router.post("/webhook/yookassa", status_code=status.HTTP_200_OK)
@beartype
async def yookassa_webhook(request: Request, db: DbSessionDep) -> dict[str, str]:
    """Handle YooKassa payment webhook.

    Validates payment status via API, checks transaction_id dedup,
    and inserts PURCHASED credit.
    """
    body = await request.json()

    event_type = body.get("event")
    if event_type != "payment.succeeded":
        return {"status": "ignored"}

    payment_object = body.get("object", {})
    payment_id: str = payment_object.get("id", "")

    if not payment_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing payment ID",
        )

    # Verify payment status by fetching from YooKassa API
    payment_data = await verify_yookassa_payment(payment_id)
    if payment_data.get("status") != "succeeded":
        return {"status": "payment_not_succeeded"}

    # Check deduplication
    if await check_transaction_exists(db, payment_id):
        return {"status": "already_processed"}

    # Extract metadata
    metadata_value = payment_data.get("metadata")
    if not isinstance(metadata_value, dict):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing metadata in payment",
        )

    metadata = cast(dict[str, object], metadata_value)
    user_id_value = metadata.get("user_id")
    credits_value = metadata.get("credits")
    package_id_value = metadata.get("package_id", "unknown")

    if not isinstance(user_id_value, str) or not isinstance(credits_value, str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing metadata in payment",
        )

    await create_credit(
        db,
        user_id=int(user_id_value),
        amount=Decimal(credits_value),
        credit_type="PURCHASED",
        description=f"Purchased credits ({str(package_id_value)} plan) via YooKassa",
        transaction_id=payment_id,
    )

    return {"status": "ok"}


@router.post("/webhook/lemonsqueezy", status_code=status.HTTP_200_OK)
@beartype
async def lemonsqueezy_webhook(request: Request, db: DbSessionDep) -> dict[str, str]:
    """Handle LemonSqueezy payment webhook.

    Validates signature, checks transaction_id dedup,
    and inserts PURCHASED credit.
    """
    body_bytes = await request.body()

    # Validate webhook signature
    signature = request.headers.get("x-signature")
    if signature and settings.lemonsqueezy_webhook_secret:
        expected_sig = hmac.new(
            settings.lemonsqueezy_webhook_secret.encode(),
            body_bytes,
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(signature, expected_sig):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid webhook signature",
            )

    body = json.loads(body_bytes)
    meta = body.get("meta", {})
    event_name = meta.get("event_name", "")

    if event_name != "order_created":
        return {"status": "ignored"}

    data = body.get("data", {})
    order_id: str = str(data.get("id", ""))

    if not order_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing order ID",
        )

    # Check deduplication
    if await check_transaction_exists(db, f"ls_{order_id}"):
        return {"status": "already_processed"}

    # Extract custom data from checkout
    custom_data_value = meta.get("custom_data", {})
    if not isinstance(custom_data_value, dict):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing custom data in webhook",
        )

    custom_data = cast(dict[str, object], custom_data_value)
    user_id_value = custom_data.get("user_id")
    credits_value = custom_data.get("credits")
    package_id_value = custom_data.get("package_id", "unknown")

    if not isinstance(user_id_value, str) or not isinstance(credits_value, str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing custom data in webhook",
        )

    await create_credit(
        db,
        user_id=int(user_id_value),
        amount=Decimal(credits_value),
        credit_type="PURCHASED",
        description=f"Purchased credits ({str(package_id_value)} plan) via LemonSqueezy",
        transaction_id=f"ls_{order_id}",
    )

    return {"status": "ok"}
