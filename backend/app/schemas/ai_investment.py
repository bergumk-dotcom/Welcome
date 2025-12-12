"""
AI Investment schemas for request/response validation
"""

from datetime import datetime, date
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field, HttpUrl
from app.models.ai_investment import InvestmentType


class AIInvestmentBase(BaseModel):
    """Base AI investment schema with common attributes"""
    company_name: str = Field(..., min_length=1, max_length=255)
    investment_type: InvestmentType
    amount: float = Field(..., gt=0)
    date: date
    opportunity_score: float = Field(default=0.0, ge=0.0, le=100.0)
    description: Optional[str] = None
    sector: Optional[str] = Field(None, max_length=100)
    stage: Optional[str] = Field(None, max_length=50)
    source_url: Optional[str] = Field(None, max_length=500)


class AIInvestmentCreate(AIInvestmentBase):
    """Schema for creating an AI investment"""
    pass


class AIInvestmentUpdate(BaseModel):
    """Schema for updating an AI investment"""
    company_name: Optional[str] = Field(None, min_length=1, max_length=255)
    investment_type: Optional[InvestmentType] = None
    amount: Optional[float] = Field(None, gt=0)
    date: Optional[date] = None
    opportunity_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    description: Optional[str] = None
    sector: Optional[str] = Field(None, max_length=100)
    stage: Optional[str] = Field(None, max_length=50)
    source_url: Optional[str] = Field(None, max_length=500)


class AIInvestmentResponse(AIInvestmentBase):
    """Schema for AI investment response"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "from_attributes": True
    }