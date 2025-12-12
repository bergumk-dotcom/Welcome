"""
Event broadcasting service for real-time notifications via Redis pub/sub
"""

import json
import logging
from datetime import datetime
from typing import Optional, Any, Dict
from redis import Redis
from app.core.config import settings

logger = logging.getLogger(__name__)


class EventBroadcaster:
    """Service to publish events to Redis for WebSocket distribution"""
    
    def __init__(self):
        self.redis: Optional[Redis] = None
        self.channel = "websocket_events"
    
    def initialize(self):
        """Initialize Redis connection"""
        try:
            self.redis = Redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
            logger.info("Event broadcaster initialized")
        except Exception as e:
            logger.error(f"Failed to initialize event broadcaster: {e}")
            raise
    
    def _publish_event(self, event_type: str, payload: Dict[str, Any], user_id: Optional[int] = None):
        """
        Publish an event to Redis pub/sub
        
        Args:
            event_type: Type of event (broadcast or user_message)
            payload: Event data to send
            user_id: Optional user ID for targeted messages
        """
        if not self.redis:
            logger.warning("Event broadcaster not initialized, skipping event")
            return
        
        try:
            message = {
                "type": event_type,
                "payload": payload,
            }
            
            if user_id:
                message["user_id"] = user_id
            
            self.redis.publish(self.channel, json.dumps(message))
            logger.debug(f"Published {event_type} event: {payload.get('type', 'unknown')}")
        except Exception as e:
            logger.error(f"Failed to publish event: {e}")
    
    def broadcast_to_all(self, event_data: Dict[str, Any]):
        """
        Broadcast an event to all connected users
        
        Args:
            event_data: Event data including type and details
        """
        self._publish_event("broadcast", event_data)
    
    def send_to_user(self, user_id: int, event_data: Dict[str, Any]):
        """
        Send an event to a specific user
        
        Args:
            user_id: Target user ID
            event_data: Event data including type and details
        """
        self._publish_event("user_message", event_data, user_id=user_id)
    
    # Convenience methods for common event types
    
    def broadcast_new_mention(self, mention_data: Dict[str, Any]):
        """
        Broadcast when new social media mentions are indexed
        
        Args:
            mention_data: Mention details (count, keywords, etc.)
        """
        event = {
            "type": "new_mention",
            "data": mention_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.broadcast_to_all(event)
        logger.info(f"Broadcasted new mention event: {mention_data.get('count', 0)} mentions")
    
    def broadcast_new_risk(self, risk_data: Dict[str, Any]):
        """
        Broadcast when a new high-severity risk is identified
        
        Args:
            risk_data: Risk details (id, severity, category, etc.)
        """
        event = {
            "type": "new_risk",
            "data": risk_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.broadcast_to_all(event)
        logger.info(f"Broadcasted new risk event: {risk_data.get('category', 'unknown')} - {risk_data.get('severity', 'unknown')}")
    
    def broadcast_risk_updated(self, risk_data: Dict[str, Any]):
        """
        Broadcast when a risk is updated (status or severity change)
        
        Args:
            risk_data: Updated risk details
        """
        event = {
            "type": "risk_updated",
            "data": risk_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.broadcast_to_all(event)
        logger.info(f"Broadcasted risk update event: Risk ID {risk_data.get('id')}")
    
    def broadcast_partner_updated(self, partner_data: Dict[str, Any]):
        """
        Broadcast when partner metrics are updated
        
        Args:
            partner_data: Partner details (id, name, metrics, etc.)
        """
        event = {
            "type": "partner_updated",
            "data": partner_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.broadcast_to_all(event)
        logger.info(f"Broadcasted partner update event: {partner_data.get('name', 'unknown')}")
    
    def notify_user_risk_alert(self, user_id: int, risk_data: Dict[str, Any]):
        """
        Send a risk alert to a specific user
        
        Args:
            user_id: Target user ID
            risk_data: Risk details
        """
        event = {
            "type": "risk_alert",
            "data": risk_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.send_to_user(user_id, event)
        logger.info(f"Sent risk alert to user {user_id}: Risk ID {risk_data.get('id')}")
    
    def broadcast_data_collection_complete(self, collection_data: Dict[str, Any]):
        """
        Broadcast when a data collection cycle completes
        
        Args:
            collection_data: Collection summary (articles, mentions, etc.)
        """
        event = {
            "type": "data_collection_complete",
            "data": collection_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.broadcast_to_all(event)
        logger.info(f"Broadcasted data collection complete event")
    
    def broadcast_ai_processing_complete(self, processing_data: Dict[str, Any]):
        """
        Broadcast when AI processing completes
        
        Args:
            processing_data: Processing summary (risks analyzed, entities extracted, etc.)
        """
        event = {
            "type": "ai_processing_complete",
            "data": processing_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.broadcast_to_all(event)
        logger.info(f"Broadcasted AI processing complete event")
    
    def close(self):
        """Close Redis connection"""
        if self.redis:
            self.redis.close()
            logger.info("Event broadcaster closed")


# Global broadcaster instance
broadcaster = EventBroadcaster()