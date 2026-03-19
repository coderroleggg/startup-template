from __future__ import annotations

from beartype import beartype
from fastapi import APIRouter
from fastapi.responses import PlainTextResponse

router = APIRouter(tags=["documentation"])

LLMS_TXT = """# Backend API Documentation

## Base URL
All endpoints are relative to the API base URL.

---

## Authentication (Google OAuth)

### GET /auth/google/login
Get the Google OAuth authorization URL. Redirect the user to this URL to begin login.

**Response (200):**
```json
{
  "auth_url": "https://accounts.google.com/o/oauth2/auth?client_id=...&redirect_uri=...&response_type=code&scope=openid+email+profile&access_type=offline&prompt=select_account"
}
```

---

### GET /auth/google/callback
Google redirects here after the user authorizes. This endpoint redirects to the frontend with the authorization code.

**Query Parameters:**
- `code` (string, required): Authorization code from Google
- `state` (string, optional): OAuth state parameter

**Response:** 302 redirect to `{FRONTEND_URL}/auth/google/callback?code={code}`

---

### POST /auth/google/callback
Exchange a Google authorization code for JWT access and refresh tokens.

Creates a new user if the email doesn't exist, or updates name/picture/google_id if it does. Grants 0.5 welcome credits to new users.

**Request Body (JSON):**
- `code` (string, required): Google OAuth authorization code

**Response (200):**
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer"
}
```

**Errors:**
- 400: Failed to exchange Google authorization code

---

### POST /auth/refresh
Refresh an expired access token using a valid refresh token.

**Request Body (JSON):**
- `refresh_token` (string, required): A valid refresh token JWT

**Response (200):**
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer"
}
```

**Errors:**
- 401: Invalid, expired, or revoked refresh token

---

### GET /auth/me
Get the current user's profile including available credits balance.

**Headers:**
- `Authorization: Bearer <token>` (required)

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "name": "John Doe",
  "profile_picture": "https://lh3.googleusercontent.com/...",
  "is_active": true,
  "created_at": "2025-01-01T00:00:00",
  "available_credits": "5.000000"
}
```

**Errors:**
- 401: Invalid or expired token

---

### POST /auth/logout
Revoke all tokens for the current user.

**Headers:**
- `Authorization: Bearer <token>` (required)

**Response:** 204 No Content

**Errors:**
- 401: Invalid or expired token

---

## Transactions

### GET /transactions
Get paginated credit transaction history for the current user.

**Headers:**
- `Authorization: Bearer <token>` (required)

**Query Parameters:**
- `page` (integer, default: 1): Page number (>= 1)
- `per_page` (integer, default: 20, max: 100): Items per page
- `credit_type` (string, optional): Filter by type: REGULAR, BONUS, PURCHASED, JOB

**Response (200):**
```json
{
  "items": [
    {
      "id": 1,
      "user_id": 1,
      "amount": "5.000000",
      "type": "PURCHASED",
      "description": "Purchased credits (pro plan) via YooKassa",
      "job_id": null,
      "transaction_id": "pay_abc123",
      "created_at": "2025-01-01T00:00:00",
      "updated_at": "2025-01-01T00:00:00"
    }
  ],
  "total": 1,
  "page": 1,
  "per_page": 20
}
```

---

## Payments

### GET /payments/packages
List all available credit packages.

**Response (200):**
```json
[
  {"id": "starter", "credits": "5", "price_rub": "490", "price_usd": "5"},
  {"id": "pro", "credits": "30", "price_rub": "2490", "price_usd": "25"},
  {"id": "business", "credits": "160", "price_rub": "9990", "price_usd": "99"}
]
```

---

### POST /payments/generate-link
Create a payment session. Currency determines the provider: RUB -> YooKassa, USD -> LemonSqueezy.

**Headers:**
- `Authorization: Bearer <token>` (required)

**Request Body (JSON):**
- `package_id` (string, required): One of "starter", "pro", "business"
- `currency` (string, required): "RUB" or "USD"

**Response (200):**
```json
{
  "confirmation_url": "https://...",
  "payment_provider": "yookassa"
}
```

**Errors:**
- 400: Invalid currency
- 404: Package not found

---

### POST /payments/webhook/yookassa
YooKassa payment webhook endpoint. Called by YooKassa when a payment succeeds.

**Note:** This endpoint is called by the payment provider, not by frontend clients.

---

### POST /payments/webhook/lemonsqueezy
LemonSqueezy payment webhook endpoint. Called by LemonSqueezy when an order is created.

**Note:** This endpoint is called by the payment provider, not by frontend clients.

---

## Jobs

### POST /jobs
Create a new async job. Pre-checks user credits and deducts them immediately.

**Headers:**
- `Authorization: Bearer <token>` (required)

**Request Body (JSON):**
- `type` (string, required): Job type identifier
- `input_data` (object, required): Job input parameters
- `pipeline_id` (string, optional): Pipeline group ID
- `dependent_on_jobs` (array of strings, optional): Job IDs that must complete first
- `required_credits` (decimal, optional): Credits needed (default: 1.0)

**Response (201):**
```json
{
  "id": "uuid-string",
  "type": "image_generation",
  "status": "queued",
  "user_id": 1,
  "pipeline_id": null,
  "input_data": {"prompt": "..."},
  "result_data": null,
  "error_message": null,
  "dependent_on_jobs": null,
  "retry_count": 0,
  "required_credits": "1.000000",
  "is_active": true,
  "created_at": "2025-01-01T00:00:00",
  "updated_at": "2025-01-01T00:00:00",
  "completed_at": null
}
```

**Errors:**
- 402: Insufficient credits (returns required and available amounts)

---

### GET /jobs
List current user's jobs (paginated).

**Headers:**
- `Authorization: Bearer <token>` (required)

**Query Parameters:**
- `page` (integer, default: 1): Page number
- `per_page` (integer, default: 20, max: 100): Items per page

**Response (200):**
```json
{
  "items": [...],
  "total": 10,
  "page": 1,
  "per_page": 20
}
```

---

### GET /jobs/{job_id}
Get a single job by ID. Must belong to the current user.

**Headers:**
- `Authorization: Bearer <token>` (required)

**Response (200):** Job object (same shape as POST /jobs response)

**Errors:**
- 404: Job not found or doesn't belong to user

---

### POST /jobs/{job_id}/cancel
Cancel a job by setting is_active=False and status=cancelled.

**Headers:**
- `Authorization: Bearer <token>` (required)

**Response (200):** Updated job object

**Errors:**
- 400: Job already in terminal state (completed/failed/cancelled)
- 404: Job not found

---

### POST /jobs/{job_id}/cost-estimate
Get the estimated cost of a job and whether the user can afford it.

**Headers:**
- `Authorization: Bearer <token>` (required)

**Response (200):**
```json
{
  "job_id": "uuid-string",
  "estimated_credits": "1.000000",
  "available_credits": "4.500000",
  "can_afford": true
}
```

**Errors:**
- 404: Job not found

---

## Credit Types

| Type | Direction | Description |
|------|-----------|-------------|
| REGULAR | + | Signup welcome bonus |
| BONUS | + | Promotional / referral credits |
| PURCHASED | + | Paid via payment provider |
| JOB | - | Spent on a job execution |

## Payment Packages

| Package | Credits | Price (RUB) | Price (USD) |
|---------|---------|-------------|-------------|
| starter | 5 | 490 | 5 |
| pro | 30 | 2490 | 25 |
| business | 160 | 9990 | 99 |

## Notes
- Authentication uses Google OAuth 2.0. No email/password login.
- Access tokens are short-lived JWTs (subject: user email). Refresh tokens are long-lived.
- Balance is always computed as SUM(amount) from the credits ledger -- never cached.
- All monetary amounts use NUMERIC(18,6) precision.
- JWT tokens are passed via Authorization: Bearer header.
- Webhook endpoints validate payment status before crediting.
- Transaction IDs are checked for deduplication to prevent double-crediting.
"""


@router.get("/llms.txt", response_class=PlainTextResponse)
@beartype
async def get_llms_txt() -> str:
    """Return full API documentation in Markdown for LLM consumption."""
    return LLMS_TXT
