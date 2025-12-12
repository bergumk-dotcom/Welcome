"""
Notification schemas
"""

import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.notification import NotificationType, NotificationSeverity


class NotificationBase(BaseModel):
    """Base notification schema"""
    type: NotificationType
    title: str = Field(..., min_length=1, max_length=255)
    body: str = Field(..., min_length=1)
    severity: NotificationSeverity = NotificationSeverity.INFO


class NotificationCreate(NotificationBase):
    """Schema for creating a notification"""
    user_id: uuid.UUID


class NotificationUpdate(BaseModel):
    """Schema for updating a notification"""
    read_at: datetime | None = None


class NotificationInDB(NotificationBase):
    """Schema for notification in database"""
    id: uuid.UUID
    user_id: uuid.UUID
    read_at: datetime | None
    created_at: datetime
    
    class Config:
        from_attributes = True


class Notification(NotificationInDB):
    """Schema for notification response"""
    pass


class NotificationList(BaseModel):
    """Schema for paginated notification list"""
    items: list[Notification]
    total: int
    page: int
    page_size: int
    has_more: bool


class UnreadCount(BaseModel):
    """Schema for unread notification count"""
    count: int


class NotificationTest(BaseModel):
    """Schema for testing notifications"""
    type: NotificationType
    title: str = Field(..., min_length=1, max_length=255)
    body: str = Field(..., min_length=1)
    severity: NotificationSeverity = NotificationSeverity.INFO
    send_email: bool = True
    send_websocket: bool = True