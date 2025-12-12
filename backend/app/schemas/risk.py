"""
Risk schemas for request/response validation
"""

from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field
from app.models.risk import RiskSeverity, RiskStatus


class RiskBase(BaseModel):
    """Base risk schema with common attributes"""
    source_id: str = Field(..., min_length=1, max_length=255)
    severity: RiskSeverity
    status: RiskStatus = RiskStatus.OPEN
    description: str = Field(..., min_length=1)
    detected_at: datetime
    category: Optional[str] = Field(None, max_length=100)
    mitigation_plan: Optional[str] = None
    resolved_at: Optional[datetime] = None
    assigned_to: Optional[str] = Field(None, max_length=255)


class RiskCreate(RiskBase):
    """Schema for creating a risk"""
    pass


class RiskUpdate(BaseModel):
    """Schema for updating a risk"""
    source_id: Optional[str] = Field(None, min_length=1, max_length=255)
    severity: Optional[RiskSeverity] = None
    status: Optional[RiskStatus] = None
    description: Optional[str] = Field(None, min_length=1)
    detected_at: Optional[datetime] = None
    category: Optional[str] = Field(None, max_length=100)
    mitigation_plan: Optional[str] = None
    resolved_at: Optional[datetime] = None
    assigned_to: Optional[str] = Field(None, max_length=255)


class RiskResponse(RiskBase):
    """Schema for risk response"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "from_attributes": True
    }