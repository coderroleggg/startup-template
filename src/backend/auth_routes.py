from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.responses import HTMLResponse
from auth import (
    get_google_auth_url, exchange_google_code_for_token, refresh_access_token,
    logout_user, require_user, oauth2_scheme
)
from models import GoogleLoginResponse, Token, RefreshTokenRequest, UserResponse
from pydantic import BaseModel
from config import FRONTEND_URL

class GoogleCallbackRequest(BaseModel):
    code: str
    state: str

auth_router = APIRouter()

@auth_router.get("/auth/google/login", response_model=GoogleLoginResponse)
async def login_google():
    """Start Google OAuth login process"""
    authorization_url = get_google_auth_url()
    return {"authorization_url": authorization_url}

@auth_router.get("/auth/google/callback")
async def google_callback_get(code: str, state: str):
    """Handle GET callback from Google - redirect to frontend with auth params"""
    import urllib.parse
    
    # Build the frontend callback URL with the code and state
    callback_path = "/auth/google/callback"
    
    # Create query parameters for the frontend
    query_params = urllib.parse.urlencode({
        "code": code,
        "state": state
    })
    
    # Redirect to the frontend callback page
    redirect_url = f"{FRONTEND_URL}{callback_path}?{query_params}"
    
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=redirect_url, status_code=302)

@auth_router.post("/auth/google/callback", response_model=Token)
async def google_callback_post(request: GoogleCallbackRequest):
    """Handle POST callback from frontend with authorization code"""
    return await exchange_google_code_for_token(request.code)

@auth_router.post("/auth/refresh", response_model=Token)
async def refresh_token_endpoint(refresh_token_request: RefreshTokenRequest):
    """Refresh access token using refresh token"""
    return await refresh_access_token(refresh_token_request.refresh_token)

@auth_router.get("/auth/me", response_model=UserResponse)
async def get_user_info(user = Depends(require_user)):
    """Get current user information"""
    return user

@auth_router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(user = Depends(require_user), token: str = Depends(oauth2_scheme)):
    """Logout user from system"""
    await logout_user(user["id"], token)