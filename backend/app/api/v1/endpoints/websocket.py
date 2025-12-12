"""
WebSocket endpoint for real-time notifications
"""

import asyncio
import logging
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.websocket import manager
from app.core.security import decode_access_token
from app.crud.user import get_user_by_email
from app.db.session import get_db

logger = logging.getLogger(__name__)

router = APIRouter()


async def authenticate_websocket(token: str, db: AsyncSession) -> Optional[int]:
    """
    Authenticate WebSocket connection using JWT token
    
    Args:
        token: JWT access token
        db: Database session
        
    Returns:
        User ID if authenticated, None otherwise
    """
    try:
        # Decode the token
        payload = decode_access_token(token)
        if payload is None:
            return None
        
        email: str = payload.get("sub")
        if email is None:
            return None
        
        # Get user from database
        user = await get_user_by_email(db, email=email)
        if user is None or not user.is_active:
            return None
        
        return user.id
    except Exception as e:
        logger.error(f"WebSocket authentication error: {e}")
        return None


@router.websocket("/ws/notifications")
async def websocket_notifications(
    websocket: WebSocket,
    token: str = Query(..., description="JWT access token for authentication")
):
    """
    WebSocket endpoint for real-time notifications
    
    Query Parameters:
        token: JWT access token for authentication
        
    Connection Flow:
        1. Client connects with token in query params
        2. Server authenticates the token
        3. If valid, connection is accepted and registered
        4. Server sends periodic heartbeats
        5. Client receives real-time event notifications
        6. Connection closes on disconnect or error
        
    Message Format:
        All messages are JSON with the following structure:
        {
            "type": "event_type",
            "data": {...},
            "timestamp": "ISO 8601 timestamp"
        }
        
    Event Types:
        - ping: Heartbeat to check connection
        - new_mention: New social media mention indexed
        - new_risk: New risk identified
        - risk_updated: Risk status or severity changed
        - partner_updated: Partner metrics updated
        - connection_established: Sent on successful connection
    """
    # Get database session
    db_gen = get_db()
    db = await anext(db_gen)
    
    try:
        # Authenticate the connection
        user_id = await authenticate_websocket(token, db)
        
        if user_id is None:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            logger.warning("WebSocket connection rejected: Invalid token")
            return
        
        # Accept and register the connection
        await manager.connect(websocket, user_id)
        logger.info(f"WebSocket connection established for user {user_id}")
        
        # Send connection confirmation
        await websocket.send_json({
            "type": "connection_established",
            "data": {
                "user_id": user_id,
                "message": "Connected to real-time notifications"
            },
            "timestamp": asyncio.get_event_loop().time()
        })
        
        # Start heartbeat task
        heartbeat_task = asyncio.create_task(send_heartbeats(websocket, user_id))
        
        try:
            # Keep connection alive and listen for client messages
            while True:
                # Wait for any message from client (e.g., pong responses)
                data = await websocket.receive_text()
                
                # Log client messages for debugging
                logger.debug(f"Received from user {user_id}: {data}")
                
                # Could handle client commands here if needed
                # For now, we just keep the connection alive
                
        except WebSocketDisconnect:
            logger.info(f"WebSocket disconnected for user {user_id}")
        except Exception as e:
            logger.error(f"WebSocket error for user {user_id}: {e}")
        finally:
            # Cancel heartbeat task
            heartbeat_task.cancel()
            try:
                await heartbeat_task
            except asyncio.CancelledError:
                pass
            
            # Unregister the connection
            await manager.disconnect(websocket, user_id)
            
    except Exception as e:
        logger.error(f"WebSocket connection error: {e}")
        try:
            await websocket.close(code=status.WS_1011_INTERNAL_ERROR)
        except Exception:
            pass
    finally:
        # Cleanup database session
        try:
            await db.close()
        except Exception:
            pass


async def send_heartbeats(websocket: WebSocket, user_id: int, interval: int = 30):
    """
    Send periodic heartbeat pings to keep connection alive
    
    Args:
        websocket: WebSocket connection
        user_id: User ID for logging
        interval: Seconds between heartbeats (default: 30)
    """
    try:
        while True:
            await asyncio.sleep(interval)
            
            # Send heartbeat
            success = await manager.send_heartbeat(websocket)
            
            if not success:
                logger.warning(f"Heartbeat failed for user {user_id}, connection may be dead")
                break
                
    except asyncio.CancelledError:
        logger.debug(f"Heartbeat task cancelled for user {user_id}")
    except Exception as e:
        logger.error(f"Heartbeat error for user {user_id}: {e}")