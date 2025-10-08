from fastapi import APIRouter, HTTPException, Header, Request, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
import os
import httpx

from database import db
from models import CreditCreate, CreditType
from auth import require_user

logger = logging.getLogger(__name__)

lava_router = APIRouter()

class Buyer(BaseModel):
    email: str

class Product(BaseModel):
    id: str
    title: str

class LavaWebhookPayload(BaseModel):
    buyer: Buyer
    amount: float
    status: str
    product: Product
    currency: str
    timestamp: str
    contractId: str
    errorMessage: str
    eventType: Optional[str] = None

OFFER_IDS = {
    "100_credits": "5420c6fa-4829-42d7-8e6f-07594de80119",
    "250_credits": "3a74f671-2ca9-4ba1-aa10-3a8a7a51ae4e", 
    "1000_credits": "7c4db7fb-1e64-4b08-952f-eb014d5c7897",
    "test_credits": "542c9f6b-0499-4c6e-85bd-6bd1a24b0209",
}

OFFER_TO_CREDITS = {
    "UltraPreview 100": 100,
    "UltraPreview 250": 250,
    "UltraPreview 1000": 1000,
    "test": 11,
}

async def get_invoice_details(contract_id: str) -> Optional[Dict[str, Any]]:
    """Fetch invoice details from Lava API using contract ID"""
    try:
        api_key = os.getenv("LAVA_API_KEY")
        if not api_key:
            logger.error("LAVA_API_KEY not configured")
            return None
        
        headers = {
            "X-Api-Key": api_key,
            "Content-Type": "application/json"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://gate.lava.top/api/v1/invoices/{contract_id}",
                headers=headers,
                timeout=30.0
            )
            
            if response.status_code != 200:
                logger.error(f"Failed to fetch invoice details: {response.status_code} - {response.text}")
                return None
            
            return response.json()
    
    except Exception as e:
        logger.error(f"Error fetching invoice details: {str(e)}", exc_info=True)
        return None

class PaymentLinkRequest(BaseModel):
    offer_name: str
    currency: str = "USD"

class PaymentLinkResponse(BaseModel):
    payment_url: str
    invoice_id: str

@lava_router.post("/lava")
async def lava_webhook(
    payload: LavaWebhookPayload,
    request: Request,
    x_api_key: Optional[str] = Header(None, alias="X-Api-Key")
):
    """Process lava.top webhook for credit purchases"""
    try:
        # Authenticate webhook request
        expected_key = os.getenv("LAVA_WEBHOOK_KEY")
        logger.info(f"EXPECTED: {expected_key}, GOT: {x_api_key}")
        if not expected_key or x_api_key != expected_key:
            logger.warning(f"Unauthorized lava webhook attempt from {request.client.host}")
            raise HTTPException(status_code=401, detail="Unauthorized")

        # Validate payment status
        if payload.status != "completed":
            logger.info(f"Ignoring lava webhook with status {payload.status}")
            return {"status": "ignored", "reason": "payment not completed"}

        # Fetch invoice details from Lava API
        invoice_details = await get_invoice_details(payload.contractId)
        offer_name = invoice_details.get("product").get("offer")
        credit_amount = OFFER_TO_CREDITS.get(offer_name)

        if not credit_amount:
            logger.warning(f"Could not determine credit amount for contract {payload.contractId}, product {payload.product.id}, offer {offer_name}")
            raise HTTPException(status_code=400, detail="Could not determine credit amount")

        # Find user by email
        user = await db.get_user_by_email(payload.buyer.email)
        if not user:
            logger.warning(f"User not found for email: {payload.buyer.email}")
            raise HTTPException(status_code=404, detail="User not found")

        # Create credit record
        credit_create = CreditCreate(
            user_id=user["id"],
            amount=credit_amount,
            type=CreditType.PURCHASED,
            description=offer_name
        )
        
        await db.create_credit(credit_create)
        
        logger.info(f"Successfully processed lava payment: {credit_amount} credits for user {user['id']} ({payload.buyer.email}) - offer: {offer_name}")
        
        return {
            "status": "success",
            "credits_added": credit_amount,
            "user_id": user["id"],
            "contract_id": payload.contractId
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing lava webhook: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@lava_router.post("/lava/generate-payment-link")
async def generate_payment_link(
    request: PaymentLinkRequest,
    user: Dict[str, Any] = Depends(require_user)
) -> PaymentLinkResponse:
    """Generate payment link for credit purchase"""
    try:
        # Validate offer name
        offer_id = OFFER_IDS.get(request.offer_name)
        if not offer_id:
            available_offers = list(OFFER_IDS.keys())
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid offer name. Available offers: {available_offers}"
            )
        
        # Get API key
        api_key = os.getenv("LAVA_API_KEY")
        if not api_key:
            logger.error("LAVA_API_KEY not configured")
            raise HTTPException(status_code=500, detail="Payment system not configured")
        
        # Prepare payment request
        payment_data = {
            "offerId": offer_id,
            "email": user["email"],
            "currency": request.currency
        }
        
        headers = {
            "X-Api-Key": api_key,
            "Content-Type": "application/json"
        }
        
        # Make API request to lava.top
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://gate.lava.top/api/v2/invoice",
                json=payment_data,
                headers=headers,
                timeout=30.0
            )
            
            if response.status_code != 201 and response.status_code != 200:
                logger.error(f"Lava API error: {response.status_code} - {response.text}")
                raise HTTPException(status_code=500, detail="Failed to generate payment link")
            
            result = response.json()
            
            if not result.get("paymentUrl") or not result.get("id"):
                logger.error(f"Invalid lava API response: {result}")
                raise HTTPException(status_code=500, detail="Invalid payment response")
            
            logger.info(f"Generated payment link for user {user['id']} ({user['email']}) - offer: {request.offer_name}")
            
            return PaymentLinkResponse(
                payment_url=result["paymentUrl"],
                invoice_id=result["id"]
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating payment link: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")