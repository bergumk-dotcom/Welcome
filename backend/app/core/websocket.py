"""
WebSocket connection manager for real-time notifications
"""

import asyncio
import json
import logging
from typing import Dict, Set, Optional
from fastapi import WebSocket
import aioredis
from app.core.config import settings

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections and message broadcasting"""
    
    def __init__(self):
        # Store active connections: user_id -> set of WebSocket connections
        self.active_connections: Dict[int, Set[WebSocket]] = {}
        # Redis pub/sub for multi-worker support
        self.redis: Optional[aioredis.Redis] = None
        self.pubsub: Optional[aioredis.client.PubSub] = None
        self.listener_task: Optional[asyncio.Task] = None
        self._lock = asyncio.Lock()
        
    async def initialize(self):
        """Initialize Redis connection for pub/sub"""
        try:
            self.redis = await aioredis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
            self.pubsub = self.redis.pubsub()
            await self.pubsub.subscribe("websocket_events")
            
            # Start listening for Redis messages
            self.listener_task = asyncio.create_task(self._listen_redis())
            logger.info("WebSocket manager initialized with Redis pub/sub")
        except Exception as e:
            logger.error(f"Failed to initialize WebSocket manager: {e}")
            raise
    
    async def shutdown(self):
        """Cleanup Redis connections"""
        if self.listener_task:
            self.listener_task.cancel()
            try:
                await self.listener_task
            except asyncio.CancelledError:
                pass
        
        if self.pubsub:
            await self.pubsub.unsubscribe("websocket_events")
            await self.pubsub.close()
        
        if self.redis:
            await self.redis.close()
        
        logger.info("WebSocket manager shut down")
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """Accept and register a new WebSocket connection"""
        await websocket.accept()
        
        async with self._lock:
            if user_id not in self.active_connections:
                self.active_connections[user_id] = set()
            self.active_connections[user_id].add(websocket)
        
        logger.info(f"User {user_id} connected. Total connections: {self._count_connections()}")
    
    async def disconnect(self, websocket: WebSocket, user_id: int):
        """Remove a WebSocket connection"""
        async with self._lock:
            if user_id in self.active_connections:
                self.active_connections[user_id].discard(websocket)
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]
        
        logger.info(f"User {user_id} disconnected. Total connections: {self._count_connections()}")
    
    async def send_personal_message(self, message: dict, user_id: int):
        """Send a message to a specific user's connections"""
        if user_id not in self.active_connections:
            return
        
        message_str = json.dumps(message)
        disconnected = set()
        
        for websocket in self.active_connections[user_id]:
            try:
                await websocket.send_text(message_str)
            except Exception as e:
                logger.error(f"Error sending to user {user_id}: {e}")
                disconnected.add(websocket)
        
        # Clean up disconnected websockets
        if disconnected:
            async with self._lock:
                self.active_connections[user_id] -= disconnected
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]
    
    async def broadcast(self, message: dict, exclude_user: Optional[int] = None):
        """Broadcast a message to all connected users"""
        message_str = json.dumps(message)
        disconnected = []
        
        for user_id, connections in list(self.active_connections.items()):
            if exclude_user and user_id == exclude_user:
                continue
            
            for websocket in list(connections):
                try:
                    await websocket.send_text(message_str)
                except Exception as e:
                    logger.error(f"Error broadcasting to user {user_id}: {e}")
                    disconnected.append((user_id, websocket))
        
        # Clean up disconnected websockets
        if disconnected:
            async with self._lock:
                for user_id, websocket in disconnected:
                    if user_id in self.active_connections:
                        self.active_connections[user_id].discard(websocket)
                        if not self.active_connections[user_id]:
                            del self.active_connections[user_id]
    
    async def send_heartbeat(self, websocket: WebSocket):
        """Send a heartbeat ping to check connection"""
        try:
            await websocket.send_json({"type": "ping", "timestamp": asyncio.get_event_loop().time()})
            return True
        except Exception:
            return False
    
    async def _listen_redis(self):
        """Listen for messages from Redis pub/sub"""
        try:
            async for message in self.pubsub.listen():
                if message["type"] == "message":
                    try:
                        data = json.loads(message["data"])
                        event_type = data.get("type")
                        
                        if event_type == "broadcast":
                            # Broadcast to all users
                            await self.broadcast(data.get("payload", {}))
                        elif event_type == "user_message":
                            # Send to specific user
                            user_id = data.get("user_id")
                            if user_id:
                                await self.send_personal_message(data.get("payload", {}), user_id)
                    except json.JSONDecodeError:
                        logger.error(f"Invalid JSON in Redis message: {message['data']}")
                    except Exception as e:
                        logger.error(f"Error processing Redis message: {e}")
        except asyncio.CancelledError:
            logger.info("Redis listener task cancelled")
        except Exception as e:
            logger.error(f"Error in Redis listener: {e}")
    
    def _count_connections(self) -> int:
        """Count total active connections"""
        return sum(len(connections) for connections in self.active_connections.values())
    
    def get_connected_users(self) -> list[int]:
        """Get list of currently connected user IDs"""
        return list(self.active_connections.keys())


# Global connection manager instance
manager = ConnectionManager()