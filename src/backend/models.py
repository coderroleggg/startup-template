from pydantic import BaseModel, field_validator, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class JobStatus(str, Enum):
    QUEUED = "queued"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class CreditType(str, Enum):
    REGULAR = "REGULAR"
    BONUS = "BONUS"
    PURCHASED = "PURCHASED"

class Job(BaseModel):
    id: str
    type: str  # 'background_removal', 'text_to_image', etc.
    status: JobStatus
    user_id: int
    input_data: Dict[str, Any]  # Original request parameters
    result_data: Optional[Dict[str, Any]] = None  # Job result when completed
    error_message: Optional[str] = None
    queue_position: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None

class JobCreate(BaseModel):
    type: str
    user_id: int
    input_data: Dict[str, Any]

# Auth models
class Token(BaseModel):
    access_token: str
    token_type: str
    expires_at: datetime
    refresh_token: Optional[str] = None
    refresh_token_expires_at: Optional[datetime] = None

class UserBase(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    profile_picture: Optional[str] = None

class UserCreate(UserBase):
    google_id: Optional[str] = None

class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class GoogleLoginResponse(BaseModel):
    authorization_url: str

# Credit models
class Credit(BaseModel):
    id: int
    user_id: int
    amount: int
    type: CreditType
    description: str
    created_at: datetime
    updated_at: datetime

class CreditCreate(BaseModel):
    user_id: int
    amount: int
    type: CreditType
    description: str

class CreditUpdate(BaseModel):
    amount: Optional[int] = None
    type: Optional[CreditType] = None
    description: Optional[str] = None
