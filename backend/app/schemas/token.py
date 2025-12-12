"""
Token schemas for JWT authentication
"""

from typing import Optional
from pydantic import BaseModel


class Token(BaseModel):
    """Schema for access token response"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for token payload data"""
    email: Optional[str] = None