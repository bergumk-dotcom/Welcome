"""
Alert Rule schemas for request/response validation
"""

from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field
from app.models.alert_rule import MetricType


class AlertRuleBase(BaseModel):
    """Base alert rule schema with common attributes"""
    name: str = Field(..., min_length=1, max_length=255)
    metric_type: MetricType
    threshold: float
    is_active: bool = True
    description: Optional[str] = None
    notification_channels: Optional[str] = Field(None, max_length=500)
    condition: str = Field(default="greater_than", max_length=50)


class AlertRuleCreate(AlertRuleBase):
    """Schema for creating an alert rule"""
    pass


class AlertRuleUpdate(BaseModel):
    """Schema for updating an alert rule"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    metric_type: Optional[MetricType] = None
    threshold: Optional[float] = None
    is_active: Optional[bool] = None
    description: Optional[str] = None
    notification_channels: Optional[str] = Field(None, max_length=500)
    condition: Optional[str] = Field(None, max_length=50)


class AlertRuleResponse(AlertRuleBase):
    """Schema for alert rule response"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "from_attributes": True
    }