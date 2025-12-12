# Phase Three Sprint 1: WebSocket Real-Time Updates - Setup Guide

## Overview

This guide covers the WebSocket infrastructure implementation for real-time notifications in the SnapDev platform.

## What Was Implemented

### Backend Components

1. **WebSocket Manager** (`backend/app/core/websocket.py`)
   - Manages WebSocket connections per user
   - Handles connection lifecycle (connect, disconnect, heartbeat)
   - Integrates with Redis pub/sub for multi-worker support
   - Broadcasts messages to all users or specific users

2. **WebSocket Endpoint** (`backend/app/api/v1/endpoints/websocket.py`)
   - Endpoint: `WS /api/v1/ws/notifications?token=<jwt_token>`
   - Authenticates users via JWT token in query params
   - Sends periodic heartbeats (every 30 seconds)
   - Handles connection errors and reconnection

3. **Event Broadcasting Service** (`backend/app/services/broadcaster.py`)
   - Publishes events to Redis pub/sub channel
   - Helper methods for common event types:
     - `broadcast_new_mention()` - New social media mentions
     - `broadcast_new_risk()` - New high-severity risks
     - `broadcast_risk_updated()` - Risk status changes
     - `broadcast_partner_updated()` - Partner metrics updates

4. **Updated Celery Tasks**
   - `ai_processing.py` - Broadcasts when high-severity risks are created
   - `ai_processing.py` - Broadcasts when partner metrics are updated
   - `data_collection.py` - Broadcasts when new mentions are indexed

5. **Main App Updates** (`backend/app/main.py`)
   - Initializes WebSocket manager on startup
   - Initializes event broadcaster on startup
   - Proper cleanup on shutdown

### Frontend Components

1. **WebSocket Context** (`frontend/src/contexts/WebSocketContext.tsx`)
   - Manages WebSocket connection lifecycle
   - Auto-reconnect with exponential backoff (max 5 attempts)
   - Event listener system for subscribing to specific events
   - Custom hooks: `useWebSocket()`, `useWebSocketEvent()`

2. **Notification Components**
   - `NotificationBell.tsx` - Bell icon with unread count badge
   - `NotificationPanel.tsx` - Dropdown panel showing recent notifications
   - `LiveIndicator.tsx` - Shows WebSocket connection status

3. **Updated Dashboard Layout**
   - Wrapped with `WebSocketProvider`
   - Added `NotificationBell` to topbar
   - Added `LiveIndicator` to topbar

4. **Updated Pages with Real-Time Updates**
   - `overview.tsx` - Auto-refreshes on new mentions, risks, partner updates
   - `risk-compliance.tsx` - Auto-refreshes on new/updated risks with toast notifications

## Installation

### 1. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

New dependencies added:
- `websockets==12.0` - WebSocket support
- `aioredis==2.0.1` - Async Redis for pub/sub

### 2. Install Frontend Dependencies

No new dependencies required. The implementation uses existing React and TypeScript features.

### 3. Verify Redis is Running

WebSocket functionality requires Redis for pub/sub:

```bash
# Check if Redis is running
redis-cli ping
# Should return: PONG

# If not running, start Redis
redis-server
```

## Testing WebSocket Functionality

### Backend Testing

1. **Start the Backend Server**

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

2. **Verify WebSocket Endpoint**

Check the logs for:
```
✓ WebSocket manager initialized
✓ Event broadcaster initialized
```

3. **Test WebSocket Connection Manually**

Using a WebSocket client (like `wscat`):

```bash
# Install wscat if needed
npm install -g wscat

# Get a JWT token first by logging in
# Then connect to WebSocket
wscat -c "ws://localhost:8000/api/v1/ws/notifications?token=YOUR_JWT_TOKEN"

# You should see:
# Connected
# < {"type":"connection_established","data":{"user_id":1,"message":"Connected to real-time notifications"},"timestamp":...}
# < {"type":"ping","timestamp":...}  (every 30 seconds)
```

4. **Test Event Broadcasting**

In a Python shell or script:

```python
from app.services.broadcaster import broadcaster
from app.core.config import settings

# Initialize broadcaster
broadcaster.initialize()

# Test broadcast
broadcaster.broadcast_new_risk({
    "id": 999,
    "partner_id": 1,
    "title": "Test Risk",
    "severity": "high",
    "category": "test",
    "risk_score": 0.85,
    "description": "This is a test risk notification"
})

# Check WebSocket client - should receive the message
```

### Frontend Testing

1. **Start the Frontend**

```bash
cd frontend
npm run dev
```

2. **Login to the Application**

Navigate to `http://localhost:5173` and login with valid credentials.

3. **Verify WebSocket Connection**

- Check browser console for: `WebSocket connected`
- Look for the **Live Indicator** in the topbar (green pulsing dot with "Live" text)
- If disconnected, it will show "Offline" with a WiFi-off icon

4. **Test Notifications**

Open browser DevTools Console and watch for WebSocket messages:

```javascript
// You should see periodic ping messages
{"type":"ping","timestamp":...}
```

5. **Trigger Real-Time Events**

**Option A: Using Celery Tasks**

```bash
# In backend directory, start Celery worker
celery -A app.core.celery_app worker --loglevel=info

# Trigger data collection (will broadcast new mentions)
python -c "from app.tasks.data_collection import fetch_data_batch; fetch_data_batch.delay()"
```

**Option B: Manual Event Broadcasting**

```python
# In Python shell with backend context
from app.services.broadcaster import broadcaster
broadcaster.initialize()

# Broadcast a new mention event
broadcaster.broadcast_new_mention({
    "keyword": "test",
    "partner_id": 1,
    "count": 5,
    "total_collected": 10
})

# Broadcast a new risk event
broadcaster.broadcast_new_risk({
    "id": 123,
    "partner_id": 1,
    "title": "Critical Security Risk",
    "severity": "critical",
    "category": "security",
    "risk_score": 0.95,
    "description": "A critical security vulnerability has been detected"
})
```

6. **Verify Frontend Behavior**

After broadcasting events, you should see:
- **Notification Bell**: Badge with unread count appears
- **Notification Panel**: Click bell to see notification details
- **Toast Notifications**: High-severity risks show toast alerts
- **Auto-Refresh**: Dashboard pages automatically refresh data
- **Browser Console**: WebSocket messages logged

## Event Types Supported

| Event Type | Description | Triggered By |
|------------|-------------|--------------|
| `connection_established` | Sent when WebSocket connects | WebSocket endpoint |
| `ping` | Heartbeat to keep connection alive | WebSocket endpoint (every 30s) |
| `new_mention` | New social media mentions indexed | Data collection task |
| `new_risk` | New high-severity risk detected | AI processing task |
| `risk_updated` | Risk status or severity changed | Manual update (future) |
| `partner_updated` | Partner metrics updated | Metrics update task |
| `data_collection_complete` | Data collection cycle finished | Data collection task |
| `ai_processing_complete` | AI processing finished | AI processing task |

## Configuration

### Backend Configuration

No additional configuration needed. WebSocket uses existing settings:
- `REDIS_URL` - For pub/sub communication
- `SECRET_KEY` - For JWT authentication
- `BACKEND_CORS_ORIGINS` - WebSocket respects CORS settings

### Frontend Configuration

WebSocket URL is automatically constructed from `VITE_API_URL`:
- HTTP → WS protocol
- HTTPS → WSS protocol
- Example: `http://localhost:8000` → `ws://localhost:8000`

## Troubleshooting

### WebSocket Won't Connect

1. **Check JWT Token**
   - Ensure user is logged in
   - Token is stored in localStorage as `auth_token`
   - Token is not expired

2. **Check Redis**
   ```bash
   redis-cli ping
   # Should return: PONG
   ```

3. **Check Backend Logs**
   - Look for "WebSocket manager initialized"
   - Check for authentication errors

4. **Check Browser Console**
   - Look for WebSocket connection errors
   - Check for CORS issues

### Events Not Received

1. **Verify Broadcaster is Initialized**
   ```python
   from app.services.broadcaster import broadcaster
   print(broadcaster.redis)  # Should not be None
   ```

2. **Check Redis Pub/Sub**
   ```bash
   redis-cli
   > SUBSCRIBE websocket_events
   # Should see messages when events are broadcast
   ```

3. **Verify WebSocket Manager is Listening**
   - Check backend logs for "Redis listener task cancelled" (shouldn't appear)
   - Ensure WebSocket connection is active

### Auto-Reconnect Not Working

1. **Check Reconnect Attempts**
   - Max attempts: 5
   - Delay: 3 seconds between attempts
   - Check browser console for reconnection messages

2. **Refresh Page**
   - If max attempts exceeded, refresh the page to reset

## Performance Considerations

- **Connection Limit**: Each user can have multiple WebSocket connections (e.g., multiple browser tabs)
- **Message Size**: Keep event payloads small (< 1KB recommended)
- **Heartbeat Interval**: 30 seconds (configurable in `websocket.py`)
- **Redis Pub/Sub**: Scales horizontally across multiple backend workers

## Security

- **Authentication**: JWT token required for WebSocket connection
- **Authorization**: Users only receive events they're authorized to see
- **Token Expiration**: WebSocket disconnects when token expires
- **CORS**: WebSocket respects CORS settings from main app

## Next Steps (Future Sprints)

1. **Sprint 2**: User-specific notifications and preferences
2. **Sprint 3**: Notification persistence and history
3. **Sprint 4**: Advanced notification filtering and routing
4. **Sprint 5**: Mobile push notifications integration

## API Documentation

WebSocket endpoint is documented in FastAPI's automatic docs:
- Swagger UI: `http://localhost:8000/api/v1/docs`
- ReDoc: `http://localhost:8000/api/v1/redoc`

Look for the "websocket" tag in the API documentation.