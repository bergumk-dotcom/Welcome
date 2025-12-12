"""
Notification endpoints
"""

import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.notification import (
    Notification,
    NotificationList,
    UnreadCount,
    NotificationTest
)
from app.crud.notification import notification as notification_crud
from app.services.notification import notification_service
from app.core.audit import log_action

router = APIRouter()


@router.get("/", response_model=NotificationList)
async def get_notifications(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    unread_only: bool = Query(False)
):
    """
    Get user's notifications with pagination
    
    - **page**: Page number (starts at 1)
    - **page_size**: Number of items per page (max 100)
    - **unread_only**: Filter to only unread notifications
    """
    skip = (page - 1) * page_size
    
    notifications, total = await notification_crud.get_by_user(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=page_size,
        unread_only=unread_only
    )
    
    has_more = (skip + len(notifications)) < total
    
    return NotificationList(
        items=notifications,
        total=total,
        page=page,
        page_size=page_size,
        has_more=has_more
    )


@router.get("/unread-count", response_model=UnreadCount)
async def get_unread_count(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Get count of unread notifications"""
    count = await notification_crud.get_unread_count(db=db, user_id=current_user.id)
    return UnreadCount(count=count)


@router.patch("/{notification_id}/read", response_model=Notification)
async def mark_notification_as_read(
    notification_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Mark a notification as read"""
    notification = await notification_crud.mark_as_read(
        db=db,
        notification_id=notification_id,
        user_id=current_user.id
    )
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    return notification


@router.post("/mark-all-read")
async def mark_all_notifications_as_read(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Mark all notifications as read"""
    count = await notification_crud.mark_all_as_read(db=db, user_id=current_user.id)
    
    await log_action(
        db=db,
        user_id=current_user.id,
        action="mark_all_notifications_read",
        resource_type="notification",
        details={"count": count}
    )
    
    return {"message": f"Marked {count} notifications as read"}


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Delete a notification"""
    success = await notification_crud.delete(
        db=db,
        notification_id=notification_id,
        user_id=current_user.id
    )
    
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    await log_action(
        db=db,
        user_id=current_user.id,
        action="delete_notification",
        resource_type="notification",
        resource_id=notification_id
    )
    
    return {"message": "Notification deleted"}


@router.post("/test", response_model=Notification)
async def send_test_notification(
    test_data: NotificationTest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """
    Send a test notification to yourself
    
    Useful for testing the notification system
    """
    notification = await notification_service.create_notification(
        db=db,
        user_id=current_user.id,
        notification_type=test_data.type,
        title=test_data.title,
        body=test_data.body,
        severity=test_data.severity,
        send_email=test_data.send_email,
        send_websocket=test_data.send_websocket
    )
    
    if not notification:
        raise HTTPException(
            status_code=400,
            detail="Failed to create notification. Check your preferences."
        )
    
    await log_action(
        db=db,
        user_id=current_user.id,
        action="send_test_notification",
        resource_type="notification",
        resource_id=notification.id
    )
    
    return notification