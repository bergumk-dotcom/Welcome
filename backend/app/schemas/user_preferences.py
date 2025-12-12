"""
User Preferences schemas
"""

import uuid
from datetime import datetime
from pydantic import BaseModel, Field


class UserPreferencesBase(BaseModel):
    """Base user preferences schema"""
    email_notifications: bool = True
    in_app_notifications: bool = True
    notification_types: dict[str, bool] = Field(
        default_factory=lambda: {
            "risk_alert": True,
            "partner_update": True,
            "investment_opportunity": True,
            "system_alert": True
        }
    )


class UserPreferencesCreate(UserPreferencesBase):
    """Schema for creating user preferences"""
    user_id: uuid.UUID


class UserPreferencesUpdate(BaseModel):
    """Schema for updating user preferences"""
    email_notifications: bool | None = None
    in_app_notifications: bool | None = None
    notification_types: dict[str, bool] | None = None


class UserPreferencesInDB(UserPreferencesBase):
    """Schema for user preferences in database"""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserPreferences(UserPreferencesInDB):
    """Schema for user preferences response"""
    pass