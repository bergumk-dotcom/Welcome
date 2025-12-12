"""
User schemas for request/response validation
"""

from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    """Base user schema with common attributes"""
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """Schema for user registration"""
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")


class UserLogin(BaseModel):
    """Schema for user login"""
    email: EmailStr
    password: str


class UserResponse(UserBase):
    """Schema for user response (excludes password)"""
    id: UUID
    role: str
    role_id: UUID | None = None
    scopes: List[str] = Field(default_factory=list)
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "from_attributes": True
    }


class UserUpdate(BaseModel):
    """Schema for user update"""
    email: EmailStr | None = None
    full_name: str | None = None
    role_id: UUID | None = None
    is_active: bool | None = None


class UserRoleUpdate(BaseModel):
    """Schema for updating user role"""
    role_id: UUID


class UserInDB(UserResponse):
    """Schema for user in database (includes hashed password)"""
    hashed_password: str