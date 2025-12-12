"""
Partner Metric schemas for request/response validation
"""

from datetime import datetime, date
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field
from app.models.partner_metric import EngagementLevel


class PartnerMetricBase(BaseModel):
    """Base partner metric schema with common attributes"""
    partner_id: UUID
    date: date
    satisfaction_score: float = Field(..., ge=0.0, le=100.0)
    engagement_level: EngagementLevel
    notes: Optional[str] = Field(None, max_length=1000)


class PartnerMetricCreate(PartnerMetricBase):
    """Schema for creating a partner metric"""
    pass


class PartnerMetricUpdate(BaseModel):
    """Schema for updating a partner metric"""
    date: Optional[date] = None
    satisfaction_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    engagement_level: Optional[EngagementLevel] = None
    notes: Optional[str] = Field(None, max_length=1000)


class PartnerMetricResponse(PartnerMetricBase):
    """Schema for partner metric response"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "from_attributes": True
    }