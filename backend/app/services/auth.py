# mypy: disable-error-code=import-untyped

from __future__ import annotations

import datetime

import httpx
from beartype import beartype
from jose import JWTError, jwt

from app.config import settings


@beartype
def create_access_token(data: dict[str, str | int | datetime.datetime]) -> str:
    """Create a JWT access token with expiration."""
    to_encode = data.copy()
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(
        minutes=settings.access_token_expire_minutes
    )
    to_encode["exp"] = expire
    encoded_jwt: str = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.algorithm
    )
    return encoded_jwt


@beartype
def create_refresh_token(email: str) -> str:
    """Create a JWT refresh token with long expiration."""
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(
        days=settings.refresh_token_expire_days
    )
    payload: dict[str, str | datetime.datetime] = {
        "sub": email,
        "type": "refresh",
        "exp": expire,
    }
    encoded_jwt: str = jwt.encode(
        payload, settings.secret_key, algorithm=settings.algorithm
    )
    return encoded_jwt


@beartype
def decode_access_token(token: str) -> dict[str, str | int] | None:
    """Decode and validate a JWT access token. Returns payload or None."""
    try:
        payload: dict[str, str | int] = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        return payload
    except JWTError:
        return None


@beartype
def get_access_token_expiry() -> datetime.datetime:
    """Return the expiry datetime for a newly created access token."""
    return datetime.datetime.now(datetime.UTC) + datetime.timedelta(
        minutes=settings.access_token_expire_minutes
    )


@beartype
def get_refresh_token_expiry() -> datetime.datetime:
    """Return the expiry datetime for a newly created refresh token."""
    return datetime.datetime.now(datetime.UTC) + datetime.timedelta(
        days=settings.refresh_token_expire_days
    )


@beartype
async def exchange_google_code(code: str) -> dict[str, str]:
    """Exchange a Google OAuth authorization code for user info.

    1. POSTs to Google token endpoint to get an access token.
    2. GETs Google userinfo endpoint with the access token.
    3. Returns dict with keys: email, name, picture, id.
    """
    async with httpx.AsyncClient() as client:
        # Step 1: Exchange code for Google access token
        token_response = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "redirect_uri": settings.google_redirect_uri,
                "grant_type": "authorization_code",
            },
        )
        token_response.raise_for_status()
        token_data = token_response.json()
        google_access_token: str = token_data["access_token"]

        # Step 2: Fetch user info
        userinfo_response = await client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {google_access_token}"},
        )
        userinfo_response.raise_for_status()
        userinfo: dict[str, str] = userinfo_response.json()

    return {
        "email": userinfo["email"],
        "name": userinfo.get("name", ""),
        "picture": userinfo.get("picture", ""),
        "id": userinfo["id"],
    }
