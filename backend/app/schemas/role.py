"""
Role schemas for request/response validation
"""

from datetime import datetime
from typing import List
from uuid import UUID
from pydantic import BaseModel, Field


class RoleBase(BaseModel):
    """Base role schema with common attributes"""
    name: str = Field(..., min_length=1, max_length=50)
    description: str | None = None
    scopes: List[str] = Field(default_factory=list)


class RoleCreate(RoleBase):
    """Schema for role creation"""
    pass


class RoleUpdate(BaseModel):
    """Schema for role update"""
    name: str | None = Field(None, min_length=1, max_length=50)
    description: str | None = None
    scopes: List[str] | None = None


class RoleResponse(RoleBase):
    """Schema for role response"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "from_attributes": True
    }


class RoleInDB(RoleResponse):
    """Schema for role in database"""
    pass