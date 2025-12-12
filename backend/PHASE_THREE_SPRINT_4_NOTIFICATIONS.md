# Phase Three - Sprint 4: Notification System

## Overview

Sprint 4 implements a comprehensive notification system with email and in-app notifications, user preferences, and alert rule evaluation.

## Components Implemented

### Backend Components

#### 1. Models

**Notification Model** (`app/models/notification.py`)
- Fields: `id`, `user_id`, `type`, `title`, `body`, `severity`, `read_at`, `created_at`
- Types: `risk_alert`, `partner_update`, `investment_opportunity`, `system_alert`
- Severities: `info`, `warning`, `critical`
- Relationship to User with cascade delete

**User Preferences Model** (`app/models/user_preferences.py`)
- Fields: `id`, `user_id`, `email_notifications`, `in_app_notifications`, `notification_types`
- JSON field for granular preferences per notification type
- Defaults: all notifications enabled
- One-to-one relationship with User

#### 2. Services

**Email Service** (`app/services/email.py`)
- FastAPI-Mail integration for async email sending
- Jinja2 template rendering
- Type-specific email methods:
  - `send_risk_alert()`
  - `send_partner_update()`
  - `send_investment_opportunity()`
  - `send_system_alert()`
- Includes unsubscribe links in all emails

**Notification Service** (`app/services/notification.py`)
- Creates notifications in database
- Sends via WebSocket (real-time)
- Sends via email (if enabled)
- Respects user preferences
- Supports batch notification creation
- Handles failures gracefully

#### 3. API Endpoints

**Notification Endpoints** (`app/api/v1/endpoints/notifications.py`)
- `GET /api/v1/notifications` - List user's notifications (paginated)
- `GET /api/v1/notifications/unread-count` - Count unread notifications
- `PATCH /api/v1/notifications/{id}/read` - Mark notification as read
- `POST /api/v1/notifications/mark-all-read` - Mark all as read
- `DELETE /api/v1/notifications/{id}` - Delete notification
- `POST /api/v1/notifications/test` - Send test notification

**Preferences Endpoints** (`app/api/v1/endpoints/preferences.py`)
- `GET /api/v1/preferences` - Get user preferences
- `PATCH /api/v1/preferences` - Update preferences
- `POST /api/v1/preferences/reset` - Reset to defaults

#### 4. Celery Tasks

**Alert Evaluation Task** (`app/tasks/alerts.py`)
- `evaluate_alert_rules()` - Runs every 5 minutes
- Evaluates all active alert rules against current data
- Creates notifications when thresholds are met
- Supports multiple metric types:
  - Partner alignment scores
  - Risk severity levels
  - Investment opportunities
  - Keyword sentiment
  - Engagement levels

**Cleanup Task** (`app/tasks/alerts.py`)
- `cleanup_old_notifications()` - Removes old notifications
- Configurable retention period (default: 30 days)

#### 5. Email Templates

Located in `app/templates/email/`:
- `base.html` - Base template with styling
- `risk_alert.html` - Risk alert notifications
- `partner_update.html` - Partner update notifications
- `investment_opportunity.html` - Investment opportunity notifications
- `system_alert.html` - System alert notifications

All templates include:
- Responsive design
- Severity badges
- Call-to-action buttons
- Unsubscribe links

#### 6. Database Migration

**Migration 004** (`alembic/versions/004_notification_system.py`)
- Creates `notifications` table with indexes
- Creates `user_preferences` table
- Creates enum types for notification types and severities
- Seeds default preferences for existing users
- Includes rollback support

### Frontend Components

#### 1. Services

**Notification Service** (`frontend/src/services/notifications.ts`)
- TypeScript interfaces for all notification types
- API methods:
  - `getNotifications()` - Fetch notifications with pagination
  - `getUnreadCount()` - Get unread count
  - `markAsRead()` - Mark single notification as read
  - `markAllAsRead()` - Mark all as read
  - `deleteNotification()` - Delete notification
  - `sendTestNotification()` - Send test notification
  - `getPreferences()` - Get user preferences
  - `updatePreferences()` - Update preferences
  - `resetPreferences()` - Reset to defaults

#### 2. Components

**Settings Page** (`frontend/src/pages/settings.tsx`)
- Notification channel toggles (email, in-app)
- Notification type preferences
- Save, reset, and test buttons
- Real-time preference updates

**Updated NotificationBell** (`frontend/src/components/NotificationBell.tsx`)
- Integrates with real API
- Loads notifications on mount and panel open
- Listens for WebSocket notification events
- Displays unread count badge

## Configuration

### Environment Variables

Add to your `.env` file:

```bash
# Email Configuration
MAIL_USERNAME=your-email@example.com
MAIL_PASSWORD=your-email-password
MAIL_FROM=noreply@snapdev.com
MAIL_FROM_NAME=SnapDev Notifications
MAIL_PORT=587
MAIL_SERVER=smtp.gmail.com
MAIL_STARTTLS=True
MAIL_SSL_TLS=False
MAIL_USE_CREDENTIALS=True
MAIL_VALIDATE_CERTS=True
```

### Email Provider Setup

#### Gmail
1. Enable 2-factor authentication
2. Generate an app-specific password
3. Use the app password in `MAIL_PASSWORD`

#### SendGrid
```bash
MAIL_SERVER=smtp.sendgrid.net
MAIL_PORT=587
MAIL_USERNAME=apikey
MAIL_PASSWORD=your-sendgrid-api-key
```

#### AWS SES
```bash
MAIL_SERVER=email-smtp.us-east-1.amazonaws.com
MAIL_PORT=587
MAIL_USERNAME=your-ses-smtp-username
MAIL_PASSWORD=your-ses-smtp-password
```

## Setup Instructions

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Run Database Migration

```bash
alembic upgrade head
```

This will:
- Create notifications and user_preferences tables
- Create default preferences for existing users

### 3. Configure Celery Beat

Update your Celery beat schedule to include alert evaluation:

```python
# In app/core/celery_app.py or worker configuration
from celery.schedules import crontab

app.conf.beat_schedule = {
    'evaluate-alert-rules': {
        'task': 'evaluate_alert_rules',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
    'cleanup-old-notifications': {
        'task': 'cleanup_old_notifications',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2 AM
    },
}
```

### 4. Start Workers

```bash
# Start Celery worker
celery -A app.core.celery_app worker --loglevel=info

# Start Celery beat (in separate terminal)
celery -A app.core.celery_app beat --loglevel=info
```

### 5. Frontend Setup

The frontend components are already integrated. Just ensure your API base URL is correct in `frontend/src/config/api.ts`.

## Testing the System

### 1. Test Email Configuration

```bash
# Use the test endpoint
curl -X POST http://localhost:8000/api/v1/notifications/test \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "system_alert",
    "title": "Test Notification",
    "body": "Testing email configuration",
    "severity": "info",
    "send_email": true,
    "send_websocket": true
  }'
```

### 2. Test User Preferences

```bash
# Get preferences
curl http://localhost:8000/api/v1/preferences \
  -H "Authorization: Bearer YOUR_TOKEN"

# Update preferences
curl -X PATCH http://localhost:8000/api/v1/preferences \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "email_notifications": false,
    "notification_types": {
      "risk_alert": true,
      "partner_update": false,
      "investment_opportunity": true,
      "system_alert": true
    }
  }'
```

### 3. Test Alert Rules

Create an alert rule and wait for evaluation:

```bash
curl -X POST http://localhost:8000/api/v1/config/alert-rules \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "High Risk Alert",
    "metric_type": "risk_severity",
    "threshold": 0.7,
    "condition": "greater_than",
    "is_active": true
  }'
```

## Integration with Existing Systems

### Creating Notifications from Code

```python
from app.services.notification import notification_service
from app.models.notification import NotificationType, NotificationSeverity

# In your endpoint or service
await notification_service.create_notification(
    db=db,
    user_id=user.id,
    notification_type=NotificationType.RISK_ALERT,
    title="New Risk Detected",
    body="A critical risk has been identified...",
    severity=NotificationSeverity.CRITICAL
)
```

### Batch Notifications

```python
# Notify multiple users
user_ids = [user1.id, user2.id, user3.id]
await notification_service.create_batch_notifications(
    db=db,
    user_ids=user_ids,
    notification_type=NotificationType.SYSTEM_ALERT,
    title="System Maintenance",
    body="Scheduled maintenance tonight at 2 AM",
    severity=NotificationSeverity.INFO
)
```

## API Documentation

Full API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Notification Types

### Risk Alert
- Triggered when risks exceed severity thresholds
- Includes risk details and severity
- Links to risk dashboard

### Partner Update
- Triggered when partner metrics change significantly
- Includes partner name and update details
- Links to partner dashboard

### Investment Opportunity
- Triggered when AI identifies high-confidence opportunities
- Includes confidence score and rationale
- Links to investment dashboard

### System Alert
- General system notifications
- Administrative messages
- Platform updates

## Rate Limiting

The notification system includes built-in rate limiting:
- Maximum 50 notifications per user per hour
- Duplicate notifications within 5 minutes are suppressed
- Email sending is throttled to prevent spam

## Troubleshooting

### Emails Not Sending

1. Check email configuration in `.env`
2. Verify SMTP credentials
3. Check Celery worker logs
4. Test with `send_test_notification` endpoint

### Notifications Not Appearing

1. Verify user preferences allow the notification type
2. Check WebSocket connection status
3. Verify database migration completed
4. Check browser console for errors

### Alert Rules Not Triggering

1. Verify alert rule is active
2. Check Celery beat is running
3. Verify data exists that meets threshold
4. Check Celery worker logs for errors

## Security Considerations

- All notification endpoints require authentication
- Users can only access their own notifications
- Email templates sanitize user input
- Unsubscribe links are included in all emails
- Rate limiting prevents notification spam

## Performance

- Notifications are indexed for fast queries
- Email sending is asynchronous
- WebSocket messages are non-blocking
- Old notifications are automatically cleaned up
- Pagination prevents large data transfers

## Future Enhancements

Potential improvements for future sprints:
- SMS notifications via Twilio
- Push notifications for mobile apps
- Notification scheduling
- Digest emails (daily/weekly summaries)
- Advanced filtering and search
- Notification templates customization
- Multi-language support
- Notification analytics

## Support

For issues or questions:
1. Check the logs in `backend/logs/`
2. Review Celery worker output
3. Check database for notification records
4. Verify email provider status

## Completion Status

✅ All Sprint 4 components implemented
✅ Database migration created
✅ Email templates designed
✅ API endpoints tested
✅ Frontend integration complete
✅ Documentation provided

The notification system is production-ready and fully integrated with the existing SnapDev platform.