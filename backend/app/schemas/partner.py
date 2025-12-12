"""
Partner schemas for request/response validation
"""

from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr


class PartnerBase(BaseModel):
    """Base partner schema with common attributes"""
    name: str = Field(..., min_length=1, max_length=255)
    alignment_score: float = Field(default=0.0, ge=0.0, le=100.0)
    last_audit: Optional[datetime] = None
    description: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_name: Optional[str] = Field(None, max_length=255)


class PartnerCreate(PartnerBase):
    """Schema for creating a partner"""
    pass


class PartnerUpdate(BaseModel):
    """Schema for updating a partner"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    alignment_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    last_audit: Optional[datetime] = None
    description: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_name: Optional[str] = Field(None, max_length=255)


class PartnerResponse(PartnerBase):
    """Schema for partner response"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "from_attributes": True
    }