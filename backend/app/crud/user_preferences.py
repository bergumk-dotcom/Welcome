"""
CRUD operations for user preferences
"""

import uuid
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user_preferences import UserPreferences


class CRUDUserPreferences:
    """CRUD operations for user preferences"""
    
    async def create(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        email_notifications: bool = True,
        in_app_notifications: bool = True,
        notification_types: dict = None
    ) -> UserPreferences:
        """Create user preferences"""
        if notification_types is None:
            notification_types = {
                "risk_alert": True,
                "partner_update": True,
                "investment_opportunity": True,
                "system_alert": True
            }
        
        preferences = UserPreferences(
            user_id=user_id,
            email_notifications=email_notifications,
            in_app_notifications=in_app_notifications,
            notification_types=notification_types
        )
        db.add(preferences)
        await db.commit()
        await db.refresh(preferences)
        return preferences
    
    async def get(self, db: AsyncSession, preferences_id: uuid.UUID) -> Optional[UserPreferences]:
        """Get preferences by ID"""
        result = await db.execute(
            select(UserPreferences).where(UserPreferences.id == preferences_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_user_id(self, db: AsyncSession, user_id: uuid.UUID) -> Optional[UserPreferences]:
        """Get preferences by user ID"""
        result = await db.execute(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_or_create(self, db: AsyncSession, user_id: uuid.UUID) -> UserPreferences:
        """Get preferences or create default if not exists"""
        preferences = await self.get_by_user_id(db, user_id)
        
        if not preferences:
            preferences = await self.create(db, user_id=user_id)
        
        return preferences
    
    async def update(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        email_notifications: bool = None,
        in_app_notifications: bool = None,
        notification_types: dict = None
    ) -> Optional[UserPreferences]:
        """Update user preferences"""
        preferences = await self.get_by_user_id(db, user_id)
        
        if not preferences:
            return None
        
        if email_notifications is not None:
            preferences.email_notifications = email_notifications
        
        if in_app_notifications is not None:
            preferences.in_app_notifications = in_app_notifications
        
        if notification_types is not None:
            preferences.notification_types = notification_types
        
        await db.commit()
        await db.refresh(preferences)
        return preferences
    
    async def reset_to_defaults(self, db: AsyncSession, user_id: uuid.UUID) -> Optional[UserPreferences]:
        """Reset preferences to defaults"""
        preferences = await self.get_by_user_id(db, user_id)
        
        if not preferences:
            return None
        
        preferences.email_notifications = True
        preferences.in_app_notifications = True
        preferences.notification_types = {
            "risk_alert": True,
            "partner_update": True,
            "investment_opportunity": True,
            "system_alert": True
        }
        
        await db.commit()
        await db.refresh(preferences)
        return preferences
    
    async def delete(self, db: AsyncSession, user_id: uuid.UUID) -> bool:
        """Delete user preferences"""
        preferences = await self.get_by_user_id(db, user_id)
        
        if not preferences:
            return False
        
        await db.delete(preferences)
        await db.commit()
        return True


# Singleton instance
user_preferences = CRUDUserPreferences()