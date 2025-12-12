# End-to-End Testing Guide

This guide outlines the procedures for verifying the complete system functionality of the Fluffy Rabbit Hug application, ensuring seamless integration between the backend and frontend.

## 1. Test Environment Setup

Before starting the end-to-End (E2E) tests, ensure the following components are running:

1.  **Backend API**: Running on `http://localhost:8000`
2.  **Celery Workers**: Running for background tasks
3.  **Redis**: Available on port 6379
4.  **Elasticsearch**: Available on port 9200
5.  **Frontend**: Running on `http://localhost:5173`

**Health Check:**
Visit `http://localhost:8000/api/v1/health` to verify the backend is operational.

## 2. Authentication Flow

### Scenario 1: New User Registration
1.  Navigate to `/register`.
2.  Enter a valid email, password, and full name.
3.  Click "Register".
4.  **Verify**: You are redirected to the Login page or Dashboard.
5.  **Backend Check**: Verify user exists in the database (`SELECT * FROM users WHERE email = '...'`).

### Scenario 2: User Login
1.  Navigate to `/login`.
2.  Enter valid credentials.
3.  Click "Login".
4.  **Verify**: You are redirected to the Dashboard. JWT token is stored in LocalStorage.
5.  **Verify**: User name/avatar appears in the top navigation bar.

### Scenario 3: Role-Based Access Control (Admin)
1.  Login as a standard user.
2.  Attempt to access `/admin` (if link exists) or hit an admin-only endpoint.
3.  **Verify**: Access is denied (403 Forbidden or UI restriction).
4.  Logout and login as an Admin user.
5.  Access Admin features.
6.  **Verify**: Admin dashboard/features are visible and functional.

## 3. Real-Time Features & Notifications

### Scenario 4: WebSocket Connection
1.  Login to the application.
2.  Open Browser DevTools > Network > WS.
3.  **Verify**: A WebSocket connection to `/ws/notifications` is established with status `101 Switching Protocols`.

### Scenario 5: Receiving Notifications
1.  Keep the browser open.
2.  **Backend Trigger**: Use the swagger UI (`/docs`) or `curl` to send a test notification:
    ```bash
    curl -X POST "http://localhost:8000/api/v1/notifications/test" \
    -H "Authorization: Bearer <YOUR_TOKEN>" \
    -H "Content-Type: application/json" \
    -d '{
      "type": "risk_alert",
      "title": "E2E Test Alert",
      "body": "This is a test notification",
      "severity": "warning",
      "send_email": false,
      "send_websocket": true
    }'
    ```
3.  **Verify**: A toast notification appears in the UI instantly.
4.  **Verify**: The notification bell icon shows an unread badge increment.

## 4. Market Insights & Data Collection

### Scenario 6: Search & Filter
1.  Navigate to "Market Insights".
2.  Enter a search term (e.g., "AI").
3.  **Verify**: Results list updates with relevant mentions.
4.  Apply a "Sentiment" filter (e.g., "Negative").
5.  **Verify**: List updates to show only negative mentions.

### Scenario 7: Trend Visualization
1.  Navigate to "Market Insights" > "Trends".
2.  **Verify**: The sentiment trend chart renders data.
3.  Change the date range (e.g., "Last 30 Days").
4.  **Verify**: The chart updates to reflect the new range.

## 5. Core Business Logic

### Scenario 8: Risk Management
1.  Navigate to "Risk Management".
2.  Select a risk from the list.
3.  Change its status to "Investigating".
4.  Add a mitigation step note.
5.  Click "Save".
6.  **Verify**: The list reflects the new status.
7.  **Backend Check**: Verify the update in the `risks` table.

### Scenario 9: Partner Management
1.  Navigate to "Partner Alignment".
2.  Click "Add Partner".
3.  Fill in partner details.
4.  Click "Create".
5.  **Verify**: New partner appears in the list.
6.  Click on the partner to view details.
7.  Add a new metric (e.g., "Q3 Revenue").
8.  **Verify**: The metric chart/list updates.

### Scenario 10: Investment Opportunities
1.  Navigate to "AI Investments".
2.  **Verify**: List of AI-identified opportunities is visible.
3.  Filter by "High Confidence" (>80%).
4.  **Verify**: Only high-confidence items are shown.

## 6. Configuration & System

### Scenario 11: Alert Rules
1.  Navigate to "Settings" > "Alert Rules".
2.  Create a new rule (e.g., "Keyword: Bankruptcy").
3.  **Verify**: Rule is saved and active.
4.  **Backend Verification**: Trigger a data collection that includes this keyword (mock data) and verify a Risk is created.

### Scenario 12: Notification Preferences
1.  Navigate to "Settings" > "Notifications".
2.  Disable "Email Notifications".
3.  Save.
4.  Reload the page.
5.  **Verify**: The setting remains disabled (persisted).

## 7. Troubleshooting Common Issues

*   **WebSocket Connection Failed**: Check if the backend is running and if the JWT token is valid/expired. Ensure Nginx/Proxy allows WS upgrades if used.
*   **Search Returns No Results**: Ensure Elasticsearch is running and has been seeded with data (`python backend/scripts/seed_data.py`).
*   **401 Unauthorized**: Token expired. Logout and login again.
*   **Background Tasks Not Running**: Check Celery worker logs (`docker-compose logs worker`).