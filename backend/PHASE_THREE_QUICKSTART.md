# Phase Three Quick Start Guide

This guide will help you get up and running with the new Enterprise features added in Phase Three: **Real-Time WebSockets**, **RBAC Security**, and **Notifications**.

## 1. Environment Setup

### Install Dependencies
Phase Three introduced new dependencies for WebSocket support (`websockets`, `aioredis`) and email handling.

```bash
cd backend
pip install -r requirements.txt
```

### Database Migrations
Phase Three added tables for Roles, Audit Logs, Notifications, and User Preferences.

```bash
cd backend
alembic upgrade head
```

### Environment Variables
Add the following to your `backend/.env` file:

```bash
# Notification System (Email)
MAIL_USERNAME=your-email@example.com
MAIL_PASSWORD=your-app-password
MAIL_FROM=noreply@snapdev.com
MAIL_PORT=587
MAIL_SERVER=smtp.gmail.com
MAIL_STARTTLS=True
MAIL_SSL_TLS=False

# Redis (Required for WebSockets)
REDIS_URL=redis://localhost:6379/0
```

## 2. Feature Verification

### A. Real-Time WebSockets
**Goal:** Verify the browser maintains a live connection.

1.  **Start Backend:** `uvicorn app.main:app --reload`
2.  **Start Frontend:** `npm run dev`
3.  **Login:** Access the dashboard.
4.  **Check Indicator:** Look for the green pulsing "Live" indicator in the top right.
    *   *Troubleshooting:* If it says "Offline", check if Redis is running (`redis-cli ping`).

### B. RBAC (Role-Based Access Control)
**Goal:** Verify different users have different access levels.

1.  **Create Admin User:**
    *   Register a new user via API or UI.
    *   (Database) Update their `role_id` to the Admin role ID (found in `roles` table).
2.  **Test Access:**
    *   **As Viewer:** Try to `POST /api/v1/partners`. Should receive `403 Forbidden`.
    *   **As Admin:** Try to access `GET /api/v1/admin/audit-logs`. Should succeed.

### C. Notification System
**Goal:** Send and receive a system alert.

1.  **Trigger Test Notification:**
    ```bash
    curl -X POST http://localhost:8000/api/v1/notifications/test \
      -H "Authorization: Bearer YOUR_TOKEN" \
      -H "Content-Type: application/json" \
      -d '{
        "type": "system_alert",
        "title": "Hello World",
        "body": "This is a test notification.",
        "severity": "info"
      }'
    ```
2.  **Verify Receipt:**
    *   **In-App:** Check the Bell icon in the frontend dashboard.
    *   **Email:** Check the inbox configured in `MAIL_USERNAME`.

## 3. Configuration & Tuning

### Adjusting Alert Rules
Alert rules run every 5 minutes via Celery Beat. You can configure them via API:

*   **Endpoint:** `POST /api/v1/config/alert-rules`
*   **Payload:**
    ```json
    {
      "rule_name": "High Risk Monitor",
      "metric_type": "risk_severity",
      "threshold": 0.8,
      "condition": "greater_than"
    }
    ```

### Managing User Roles
Roles are defined in the database but seeded via code.
*   **Default Roles:** Admin, Analyst, Viewer.
*   To add a custom role, use the `POST /api/v1/admin/roles` endpoint (requires Admin scope).

## 4. Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **WebSocket "Connection Failed"** | Redis is down or JWT expired | Ensure `redis-server` is running. Log out and back in to refresh token. |
| **Emails not sending** | SMTP Auth failure | Check `MAIL_PASSWORD`. For Gmail, you MUST use an "App Password", not your login password. |
| **403 Forbidden on new endpoints** | Missing Scope | Your user role might not have the new scopes. Ask an Admin to update your role. |
| **Audit Logs empty** | Feature disabled | Check `app/core/audit.py`. It is enabled by default for all modification requests. |
