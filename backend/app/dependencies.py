from __future__ import annotations

from typing import Annotated

from beartype import beartype
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.database import DbSession, get_db
from app.models.user import User
from app.services.auth import decode_access_token
from app.services.users import get_user_by_email

security = HTTPBearer()

DbSessionDep = Annotated[DbSession, Depends(get_db)]


@beartype
async def get_current_user(
    db: DbSessionDep,
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
) -> User:
    """Extract and validate the current user from the JWT bearer token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise credentials_exception

    email = payload.get("sub")
    if email is None or not isinstance(email, str):
        raise credentials_exception

    if payload.get("type") == "refresh":
        raise credentials_exception

    user = await get_user_by_email(db, email)
    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated",
        )

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
