"""
Audit Log schemas for request/response validation
"""

from datetime import datetime
from typing import Any, Dict
from uuid import UUID
from pydantic import BaseModel, Field


class AuditLogBase(BaseModel):
    """Base audit log schema with common attributes"""
    action: str = Field(..., min_length=1, max_length=100)
    resource_type: str = Field(..., min_length=1, max_length=50)
    resource_id: str | None = None
    ip_address: str | None = None
    user_agent: str | None = None
    request_data: Dict[str, Any] | None = None
    response_data: Dict[str, Any] | None = None
    status_code: int | None = None
    error_message: str | None = None


class AuditLogCreate(AuditLogBase):
    """Schema for audit log creation"""
    user_id: UUID | None = None


class AuditLogResponse(AuditLogBase):
    """Schema for audit log response"""
    id: UUID
    user_id: UUID | None
    created_at: datetime
    
    model_config = {
        "from_attributes": True
    }


class AuditLogFilter(BaseModel):
    """Schema for filtering audit logs"""
    user_id: UUID | None = None
    action: str | None = None
    resource_type: str | None = None
    resource_id: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=100, ge=1, le=1000)


class AuditLogInDB(AuditLogResponse):
    """Schema for audit log in database"""
    pass