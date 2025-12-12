"""
Monitored Keyword schemas for request/response validation
"""

from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field
from app.models.monitored_keyword import KeywordCategory


class MonitoredKeywordBase(BaseModel):
    """Base monitored keyword schema with common attributes"""
    term: str = Field(..., min_length=1, max_length=255)
    category: KeywordCategory
    is_active: bool = True
    description: Optional[str] = Field(None, max_length=500)


class MonitoredKeywordCreate(MonitoredKeywordBase):
    """Schema for creating a monitored keyword"""
    pass


class MonitoredKeywordUpdate(BaseModel):
    """Schema for updating a monitored keyword"""
    term: Optional[str] = Field(None, min_length=1, max_length=255)
    category: Optional[KeywordCategory] = None
    is_active: Optional[bool] = None
    description: Optional[str] = Field(None, max_length=500)


class MonitoredKeywordResponse(MonitoredKeywordBase):
    """Schema for monitored keyword response"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "from_attributes": True
    }