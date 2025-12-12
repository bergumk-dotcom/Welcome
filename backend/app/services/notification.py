"""
Notification service for creating and sending notifications
"""

import logging
import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.notification import Notification, NotificationType, NotificationSeverity
from app.models.user_preferences import UserPreferences
from app.services.email import email_service
from app.core.websocket import manager as websocket_manager
from app.crud.notification import notification as notification_crud
from app.crud.user_preferences import user_preferences as preferences_crud

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for creating and sending notifications"""
    
    async def create_notification(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        notification_type: NotificationType,
        title: str,
        body: str,
        severity: NotificationSeverity = NotificationSeverity.INFO,
        send_email: bool = True,
        send_websocket: bool = True
    ) -> Notification:
        """
        Create a notification and send it via configured channels
        
        Args:
            db: Database session
            user_id: User to notify
            notification_type: Type of notification
            title: Notification title
            body: Notification body
            severity: Notification severity
            send_email: Whether to send email
            send_websocket: Whether to send via WebSocket
            
        Returns:
            Created notification
        """
        try:
            # Get user preferences
            preferences = await preferences_crud.get_by_user_id(db, user_id=user_id)
            
            # Check if user wants this type of notification
            if preferences:
                # Check in-app notifications
                if not preferences.in_app_notifications:
                    send_websocket = False
                
                # Check email notifications
                if not preferences.email_notifications:
                    send_email = False
                
                # Check specific notification type
                notification_types = preferences.notification_types or {}
                if not notification_types.get(notification_type.value, True):
                    logger.info(f"User {user_id} has disabled {notification_type} notifications")
                    return None
            
            # Create notification in database
            notification = await notification_crud.create(
                db,
                user_id=user_id,
                type=notification_type,
                title=title,
                body=body,
                severity=severity
            )
            
            # Send via WebSocket if enabled
            if send_websocket:
                await self._send_websocket_notification(notification)
            
            # Send via email if enabled
            if send_email:
                await self._send_email_notification(notification)
            
            logger.info(f"Notification created for user {user_id}: {title}")
            return notification
            
        except Exception as e:
            logger.error(f"Failed to create notification: {str(e)}")
            raise
    
    async def create_batch_notifications(
        self,
        db: AsyncSession,
        user_ids: List[uuid.UUID],
        notification_type: NotificationType,
        title: str,
        body: str,
        severity: NotificationSeverity = NotificationSeverity.INFO
    ) -> List[Notification]:
        """
        Create notifications for multiple users
        
        Args:
            db: Database session
            user_ids: List of user IDs to notify
            notification_type: Type of notification
            title: Notification title
            body: Notification body
            severity: Notification severity
            
        Returns:
            List of created notifications
        """
        notifications = []
        
        for user_id in user_ids:
            try:
                notification = await self.create_notification(
                    db=db,
                    user_id=user_id,
                    notification_type=notification_type,
                    title=title,
                    body=body,
                    severity=severity
                )
                if notification:
                    notifications.append(notification)
            except Exception as e:
                logger.error(f"Failed to create notification for user {user_id}: {str(e)}")
                continue
        
        logger.info(f"Created {len(notifications)} batch notifications")
        return notifications
    
    async def _send_websocket_notification(self, notification: Notification):
        """Send notification via WebSocket"""
        try:
            message = {
                "type": "notification",
                "data": {
                    "id": str(notification.id),
                    "type": notification.type.value,
                    "title": notification.title,
                    "body": notification.body,
                    "severity": notification.severity.value,
                    "created_at": notification.created_at.isoformat()
                }
            }
            
            await websocket_manager.send_personal_message(
                message=message,
                user_id=int(str(notification.user_id).replace('-', '')[:8], 16)  # Convert UUID to int
            )
            
        except Exception as e:
            logger.error(f"Failed to send WebSocket notification: {str(e)}")
    
    async def _send_email_notification(self, notification: Notification):
        """Send notification via email"""
        try:
            # Get user email from notification relationship
            user = notification.user
            if not user or not user.email:
                logger.warning(f"No email found for user {notification.user_id}")
                return
            
            dashboard_url = "http://localhost:5173"  # TODO: Get from config
            
            # Send appropriate email based on notification type
            if notification.type == NotificationType.RISK_ALERT:
                await email_service.send_risk_alert(
                    recipient=user.email,
                    risk_title=notification.title,
                    risk_severity=notification.severity.value,
                    risk_description=notification.body,
                    dashboard_url=dashboard_url
                )
            elif notification.type == NotificationType.PARTNER_UPDATE:
                await email_service.send_partner_update(
                    recipient=user.email,
                    partner_name=notification.title,
                    update_type=notification.severity.value,
                    update_description=notification.body,
                    dashboard_url=dashboard_url
                )
            elif notification.type == NotificationType.INVESTMENT_OPPORTUNITY:
                await email_service.send_investment_opportunity(
                    recipient=user.email,
                    opportunity_title=notification.title,
                    opportunity_description=notification.body,
                    confidence_score=0.85,  # TODO: Extract from notification data
                    dashboard_url=dashboard_url
                )
            elif notification.type == NotificationType.SYSTEM_ALERT:
                await email_service.send_system_alert(
                    recipient=user.email,
                    alert_title=notification.title,
                    alert_message=notification.body,
                    dashboard_url=dashboard_url
                )
            
        except Exception as e:
            logger.error(f"Failed to send email notification: {str(e)}")


# Singleton instance
notification_service = NotificationService()