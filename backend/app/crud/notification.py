"""
CRUD operations for notifications
"""

import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.notification import Notification, NotificationType, NotificationSeverity


class CRUDNotification:
    """CRUD operations for notifications"""
    
    async def create(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        type: NotificationType,
        title: str,
        body: str,
        severity: NotificationSeverity = NotificationSeverity.INFO
    ) -> Notification:
        """Create a new notification"""
        notification = Notification(
            user_id=user_id,
            type=type,
            title=title,
            body=body,
            severity=severity
        )
        db.add(notification)
        await db.commit()
        await db.refresh(notification)
        return notification
    
    async def get(self, db: AsyncSession, notification_id: uuid.UUID) -> Optional[Notification]:
        """Get a notification by ID"""
        result = await db.execute(
            select(Notification).where(Notification.id == notification_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_user(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        skip: int = 0,
        limit: int = 50,
        unread_only: bool = False
    ) -> tuple[List[Notification], int]:
        """
        Get notifications for a user with pagination
        
        Returns:
            Tuple of (notifications, total_count)
        """
        # Build query
        query = select(Notification).where(Notification.user_id == user_id)
        
        if unread_only:
            query = query.where(Notification.read_at.is_(None))
        
        # Get total count
        count_query = select(func.count()).select_from(Notification).where(
            Notification.user_id == user_id
        )
        if unread_only:
            count_query = count_query.where(Notification.read_at.is_(None))
        
        total_result = await db.execute(count_query)
        total = total_result.scalar_one()
        
        # Get paginated results
        query = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit)
        result = await db.execute(query)
        notifications = result.scalars().all()
        
        return list(notifications), total
    
    async def get_unread_count(self, db: AsyncSession, user_id: uuid.UUID) -> int:
        """Get count of unread notifications for a user"""
        result = await db.execute(
            select(func.count()).select_from(Notification).where(
                and_(
                    Notification.user_id == user_id,
                    Notification.read_at.is_(None)
                )
            )
        )
        return result.scalar_one()
    
    async def mark_as_read(
        self,
        db: AsyncSession,
        notification_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Notification]:
        """Mark a notification as read"""
        notification = await self.get(db, notification_id)
        
        if not notification or notification.user_id != user_id:
            return None
        
        notification.read_at = datetime.utcnow()
        await db.commit()
        await db.refresh(notification)
        return notification
    
    async def mark_all_as_read(self, db: AsyncSession, user_id: uuid.UUID) -> int:
        """Mark all notifications as read for a user"""
        result = await db.execute(
            select(Notification).where(
                and_(
                    Notification.user_id == user_id,
                    Notification.read_at.is_(None)
                )
            )
        )
        notifications = result.scalars().all()
        
        count = 0
        for notification in notifications:
            notification.read_at = datetime.utcnow()
            count += 1
        
        await db.commit()
        return count
    
    async def delete(
        self,
        db: AsyncSession,
        notification_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """Delete a notification"""
        notification = await self.get(db, notification_id)
        
        if not notification or notification.user_id != user_id:
            return False
        
        await db.delete(notification)
        await db.commit()
        return True
    
    async def delete_old_notifications(
        self,
        db: AsyncSession,
        days: int = 30
    ) -> int:
        """Delete notifications older than specified days"""
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        result = await db.execute(
            select(Notification).where(Notification.created_at < cutoff_date)
        )
        notifications = result.scalars().all()
        
        count = 0
        for notification in notifications:
            await db.delete(notification)
            count += 1
        
        await db.commit()
        return count


# Singleton instance
notification = CRUDNotification()