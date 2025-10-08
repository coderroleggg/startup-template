import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
import httpx

from database import db
from models import Token, UserBase, UserCreate, UserResponse, RefreshTokenRequest
from config import (
    GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REDIRECT_URI,
    GOOGLE_AUTH_URL, GOOGLE_TOKEN_URL, GOOGLE_USERINFO_URL,
    JWT_SECRET_KEY, JWT_ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS
)

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token", auto_error=False)

# JWT token functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expires_delta = expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expires_delta = timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

def verify_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        email: str = payload.get("sub")
        return {"email": email} if email else None
    except JWTError:
        return None

# User authentication
async def get_current_user(token: Optional[str] = Depends(oauth2_scheme)) -> Optional[Dict[str, Any]]:
    if not token:
        return None
    
    token_data = verify_token(token)
    if not token_data:
        return None
    
    return await db.get_user_by_email(token_data["email"])

def require_user(user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

# Google OAuth
def get_google_auth_url(state: str = None) -> str:
    if state is None:
        state = secrets.token_urlsafe(32)
    
    params = {
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "access_type": "offline",
        "prompt": "select_account"
    }
    
    query_string = "&".join([f"{k}={v}" for k, v in params.items()])
    return f"{GOOGLE_AUTH_URL}?{query_string}"

async def exchange_google_code_for_token(code: str) -> Token:
    token_data = {
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": GOOGLE_REDIRECT_URI
    }
    
    async with httpx.AsyncClient() as client:
        # Get token from Google
        token_response = await client.post(GOOGLE_TOKEN_URL, data=token_data)
        if token_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to get token from Google"
            )
        
        token_json = token_response.json()
        google_access_token = token_json.get("access_token")
        
        # Get user info
        headers = {"Authorization": f"Bearer {google_access_token}"}
        userinfo_response = await client.get(GOOGLE_USERINFO_URL, headers=headers)
        
        if userinfo_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to get user information"
            )
        
        userinfo = userinfo_response.json()
        
        if not userinfo.get("email"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email not provided"
            )
        
        # Extract user data
        email = userinfo["email"]
        name = userinfo.get("name", email.split("@")[0])
        profile_picture = userinfo.get("picture")
        google_id = userinfo.get("sub")
        
        # Create or update user (create_user handles both cases now)
        user = await db.create_user(email, name, profile_picture, google_id)
        
        # Create tokens
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        refresh_token_expires = timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        
        access_token = create_access_token({"sub": email}, access_token_expires)
        refresh_token = create_refresh_token({"sub": email})
        
        expires_at = datetime.utcnow() + access_token_expires
        refresh_expires_at = datetime.utcnow() + refresh_token_expires
        
        # Save tokens
        await db.save_user_token(user["id"], access_token, expires_at, refresh_token, refresh_expires_at)
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_at=expires_at,
            refresh_token=refresh_token,
            refresh_token_expires_at=refresh_expires_at
        )

async def refresh_access_token(refresh_token: str) -> Token:
    try:
        payload = jwt.decode(refresh_token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        email = payload.get("sub")
        if not email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # Verify token exists in database (expiration already filtered in query)
        token_record = await db.get_user_token(refresh_token)
        if not token_record:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token not found or expired"
            )
        
        # Create new tokens
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        refresh_token_expires = timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        
        new_access_token = create_access_token({"sub": email}, access_token_expires)
        new_refresh_token = create_refresh_token({"sub": email})
        
        now = datetime.utcnow()
        expires_at = now + access_token_expires
        refresh_expires_at = now + refresh_token_expires
        
        # Update tokens in database
        await db.update_user_token(refresh_token, new_access_token, expires_at, new_refresh_token, refresh_expires_at)
        
        return Token(
            access_token=new_access_token,
            token_type="bearer",
            expires_at=expires_at,
            refresh_token=new_refresh_token,
            refresh_token_expires_at=refresh_expires_at
        )
        
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

async def logout_user(user_id: int, token: str):
    await db.delete_user_token(user_id, token)