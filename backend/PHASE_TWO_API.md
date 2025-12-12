# Phase Two API Documentation

Complete REST API documentation for all Phase Two features.

## Table of Contents

1. [Authentication](#authentication)
2. [Market Insights](#market-insights)
3. [Partner Management](#partner-management)
4. [AI Investments](#ai-investments)
5. [Risk Management](#risk-management)
6. [Configuration](#configuration)
7. [Data Collection](#data-collection)
8. [Common Response Formats](#common-response-formats)

---

## Authentication

All endpoints (except `/health` and `/`) require authentication via JWT Bearer token.

### Get Token

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=yourpassword"
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Using Token

Include the token in the Authorization header for all subsequent requests:

```bash
curl -X GET http://localhost:8000/api/v1/insights/summary \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## Market Insights

Endpoints for searching and analyzing social media mentions and market trends.

### Search Social Mentions

Search social mentions from Elasticsearch with filters.

**Endpoint:** `GET /api/v1/insights/mentions`

**Query Parameters:**
- `query` (required): Search query text
- `platform` (optional): Filter by platform (twitter, reddit, etc.)
- `sentiment` (optional): Filter by sentiment (positive, negative, neutral)
- `date_range` (optional): Number of days to look back
- `limit` (optional): Number of results (default: 10, max: 100)
- `offset` (optional): Pagination offset (default: 0)

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/insights/mentions?query=AI&sentiment=positive&limit=20" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "results": [
    {
      "id": "abc123",
      "score": 1.5,
      "source": {
        "platform": "twitter",
        "username": "techuser",
        "text": "Amazing AI breakthrough!",
        "created_at": "2024-01-15T10:30:00Z",
        "sentiment": {
          "label": "positive",
          "score": 0.95,
          "confidence": "high"
        }
      }
    }
  ],
  "total": 150,
  "took": 45,
  "max_score": 1.5
}
```

### Get Sentiment Trends

Get sentiment trends over time for dashboard visualization.

**Endpoint:** `GET /api/v1/insights/trends`

**Query Parameters:**
- `days` (optional): Number of days to analyze (default: 7, max: 90)
- `keyword` (optional): Filter by specific keyword

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/insights/trends?days=30&keyword=AI" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
[
  {
    "date": "2024-01-15",
    "positive": 45,
    "negative": 12,
    "neutral": 33,
    "total": 90,
    "avg_score": 0.65
  },
  {
    "date": "2024-01-16",
    "positive": 52,
    "negative": 8,
    "neutral": 40,
    "total": 100,
    "avg_score": 0.72
  }
]
```

### Get Dashboard Summary

Get aggregated statistics for dashboard overview.

**Endpoint:** `GET /api/v1/insights/summary`

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/insights/summary" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "total_mentions": 1250,
  "total_articles": 340,
  "sentiment_breakdown": {
    "positive": 650,
    "negative": 200,
    "neutral": 400
  },
  "top_keywords": [
    {"keyword": "AI", "count": 450},
    {"keyword": "machine learning", "count": 320}
  ],
  "recent_risks": 5,
  "active_partners": 12,
  "total_investments": 8
}
```

---

## Partner Management

Endpoints for managing partner relationships and metrics.

### List Partners

Get all partners with pagination.

**Endpoint:** `GET /api/v1/partners`

**Query Parameters:**
- `skip` (optional): Number of records to skip (default: 0)
- `limit` (optional): Maximum records to return (default: 100, max: 1000)

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/partners?limit=50" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "items": [
    {
      "id": "uuid-here",
      "name": "TechCorp Inc",
      "alignment_score": 85.5,
      "last_audit": "2024-01-10T00:00:00Z",
      "description": "Leading technology partner",
      "contact_email": "contact@techcorp.com",
      "contact_name": "John Doe",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-15T00:00:00Z"
    }
  ],
  "total": 25,
  "skip": 0,
  "limit": 50
}
```

### Create Partner

Create a new partner.

**Endpoint:** `POST /api/v1/partners`

**Request Body:**
```json
{
  "name": "NewPartner LLC",
  "alignment_score": 75.0,
  "description": "New strategic partner",
  "contact_email": "contact@newpartner.com",
  "contact_name": "Jane Smith",
  "last_audit": "2024-01-15T00:00:00Z"
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/partners" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "NewPartner LLC",
    "alignment_score": 75.0,
    "contact_email": "contact@newpartner.com"
  }'
```

### Get Partner Details

Get specific partner by ID.

**Endpoint:** `GET /api/v1/partners/{partner_id}`

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/partners/uuid-here" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Update Partner

Update partner details.

**Endpoint:** `PATCH /api/v1/partners/{partner_id}`

**Request Body:** (all fields optional)
```json
{
  "alignment_score": 88.0,
  "description": "Updated description",
  "last_audit": "2024-01-20T00:00:00Z"
}
```

**Example:**
```bash
curl -X PATCH "http://localhost:8000/api/v1/partners/uuid-here" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"alignment_score": 88.0}'
```

### Delete Partner

Delete a partner and all associated metrics.

**Endpoint:** `DELETE /api/v1/partners/{partner_id}`

**Example:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/partners/uuid-here" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Get Partner Metrics

Get metrics history for a partner.

**Endpoint:** `GET /api/v1/partners/{partner_id}/metrics`

**Query Parameters:**
- `limit` (optional): Maximum metrics to return (default: 100, max: 1000)

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/partners/uuid-here/metrics" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Add Partner Metric

Add a new metric for a partner.

**Endpoint:** `POST /api/v1/partners/{partner_id}/metrics`

**Request Body:**
```json
{
  "metric_name": "customer_satisfaction",
  "metric_value": 4.5,
  "recorded_at": "2024-01-15T00:00:00Z",
  "notes": "Q1 survey results"
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/partners/uuid-here/metrics" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "metric_name": "customer_satisfaction",
    "metric_value": 4.5,
    "recorded_at": "2024-01-15T00:00:00Z"
  }'
```

---

## AI Investments

Endpoints for managing AI-identified investment opportunities.

### List Investments

Get investment opportunities with filters.

**Endpoint:** `GET /api/v1/investments`

**Query Parameters:**
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Maximum records (default: 100, max: 1000)
- `investment_type` (optional): Filter by type (startup, technology, market, partnership)
- `sector` (optional): Filter by sector
- `min_score` (optional): Minimum confidence score (0-100)
- `days` (optional): Only show opportunities from last N days

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/investments?investment_type=startup&min_score=80" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "items": [
    {
      "id": "uuid-here",
      "opportunity_name": "AI Startup XYZ",
      "investment_type": "startup",
      "confidence_score": 85.5,
      "sector": "healthcare",
      "description": "Revolutionary AI healthcare platform",
      "estimated_value": 5000000.0,
      "risk_factors": ["market competition", "regulatory"],
      "data_sources": ["news", "social_media"],
      "identified_at": "2024-01-15T00:00:00Z",
      "created_at": "2024-01-15T00:00:00Z",
      "updated_at": "2024-01-15T00:00:00Z"
    }
  ],
  "total": 15,
  "skip": 0,
  "limit": 100
}
```

### Create Investment

Create a new investment opportunity.

**Endpoint:** `POST /api/v1/investments`

**Request Body:**
```json
{
  "opportunity_name": "New AI Venture",
  "investment_type": "startup",
  "confidence_score": 82.0,
  "sector": "fintech",
  "description": "AI-powered financial services",
  "estimated_value": 3000000.0,
  "risk_factors": ["market volatility"],
  "data_sources": ["news", "market_data"],
  "identified_at": "2024-01-15T00:00:00Z"
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/investments" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "opportunity_name": "New AI Venture",
    "investment_type": "startup",
    "confidence_score": 82.0,
    "identified_at": "2024-01-15T00:00:00Z"
  }'
```

### Get Investment Details

Get specific investment by ID.

**Endpoint:** `GET /api/v1/investments/{investment_id}`

### Update Investment

Update investment details.

**Endpoint:** `PATCH /api/v1/investments/{investment_id}`

### Delete Investment

Delete an investment opportunity.

**Endpoint:** `DELETE /api/v1/investments/{investment_id}`

---

## Risk Management

Endpoints for managing risks and compliance issues.

### List Risks

Get risks with filters.

**Endpoint:** `GET /api/v1/risks`

**Query Parameters:**
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Maximum records (default: 100, max: 1000)
- `severity` (optional): Filter by severity (low, medium, high, critical)
- `status` (optional): Filter by status (open, investigating, mitigating, resolved, false_positive)
- `days` (optional): Only show risks from last N days

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/risks?severity=high&status=open" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "items": [
    {
      "id": "uuid-here",
      "title": "Negative sentiment spike",
      "description": "Unusual increase in negative mentions",
      "severity": "high",
      "status": "investigating",
      "category": "reputation",
      "detected_at": "2024-01-15T10:00:00Z",
      "source_data": {"platform": "twitter", "mentions": 150},
      "mitigation_steps": "Monitor closely and prepare response",
      "resolved_at": null,
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T12:00:00Z"
    }
  ],
  "total": 8,
  "skip": 0,
  "limit": 100
}
```

### Get Risk Statistics

Get aggregated risk statistics.

**Endpoint:** `GET /api/v1/risks/stats`

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/risks/stats" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "total": 45,
  "by_severity": {
    "low": 15,
    "medium": 18,
    "high": 10,
    "critical": 2
  },
  "by_status": {
    "open": 12,
    "investigating": 8,
    "mitigating": 5,
    "resolved": 18,
    "false_positive": 2
  },
  "by_category": {
    "reputation": 15,
    "compliance": 10,
    "security": 8,
    "operational": 12
  },
  "open_critical": 2,
  "open_high": 7
}
```

### Get Risk Details

Get specific risk by ID.

**Endpoint:** `GET /api/v1/risks/{risk_id}`

### Update Risk

Update risk status or mitigation details.

**Endpoint:** `PATCH /api/v1/risks/{risk_id}`

**Request Body:** (all fields optional)
```json
{
  "status": "mitigating",
  "mitigation_steps": "Implemented monitoring and response plan",
  "resolved_at": null
}
```

**Example:**
```bash
curl -X PATCH "http://localhost:8000/api/v1/risks/uuid-here" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "resolved", "resolved_at": "2024-01-20T00:00:00Z"}'
```

### Delete Risk

Delete a risk (consider marking as false_positive instead).

**Endpoint:** `DELETE /api/v1/risks/{risk_id}`

---

## Configuration

Endpoints for managing monitored keywords and alert rules.

### List Keywords

Get all monitored keywords.

**Endpoint:** `GET /api/v1/config/keywords`

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/config/keywords" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
[
  {
    "id": "uuid-here",
    "keyword": "artificial intelligence",
    "category": "technology",
    "priority": 8,
    "is_active": true,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

### Add Keyword

Add a new keyword to monitor.

**Endpoint:** `POST /api/v1/config/keywords`

**Request Body:**
```json
{
  "keyword": "machine learning",
  "category": "technology",
  "priority": 7,
  "is_active": true
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/config/keywords" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "machine learning",
    "category": "technology",
    "priority": 7
  }'
```

### Remove Keyword

Remove a monitored keyword.

**Endpoint:** `DELETE /api/v1/config/keywords/{keyword_id}`

**Example:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/config/keywords/uuid-here" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### List Alert Rules

Get all alert rules.

**Endpoint:** `GET /api/v1/config/alert-rules`

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/config/alert-rules" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Create Alert Rule

Create a new alert rule.

**Endpoint:** `POST /api/v1/config/alert-rules`

**Request Body:**
```json
{
  "rule_name": "High Negative Sentiment",
  "rule_type": "sentiment",
  "conditions": {
    "sentiment": "negative",
    "threshold": 0.8,
    "min_mentions": 10
  },
  "severity": "high",
  "description": "Alert when negative sentiment exceeds threshold",
  "is_active": true
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/config/alert-rules" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "rule_name": "High Negative Sentiment",
    "rule_type": "sentiment",
    "conditions": {"sentiment": "negative", "threshold": 0.8},
    "severity": "high"
  }'
```

### Update Alert Rule

Update an alert rule.

**Endpoint:** `PATCH /api/v1/config/alert-rules/{rule_id}`

### Delete Alert Rule

Delete an alert rule.

**Endpoint:** `DELETE /api/v1/config/alert-rules/{rule_id}`

---

## Data Collection

Endpoints for managing data collection tasks.

### Trigger Collection

Manually trigger data collection.

**Endpoint:** `POST /api/v1/collection/trigger`

**Query Parameters:**
- `source` (required): Data source (social, news, or all)

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/collection/trigger?source=all" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "message": "Collection tasks queued successfully: social_media:task-id-1, news:task-id-2"
}
```

### Get Collection Status

Get current collection status.

**Endpoint:** `GET /api/v1/collection/status`

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/collection/status" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "is_running": true,
  "last_run": "2024-01-15T10:00:00Z",
  "next_run": "2024-01-15T11:00:00Z",
  "status": "running",
  "message": "Collection tasks are running"
}
```

### Get Collection History

Get collection history (placeholder for future implementation).

**Endpoint:** `GET /api/v1/collection/history`

**Query Parameters:**
- `limit` (optional): Maximum history entries (default: 50, max: 500)

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/collection/history?limit=20" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Common Response Formats

### Paginated Response

```json
{
  "items": [...],
  "total": 100,
  "skip": 0,
  "limit": 50
}
```

### Message Response

```json
{
  "message": "Operation completed successfully"
}
```

### Error Response

```json
{
  "detail": "Error message here"
}
```

---

## HTTP Status Codes

- `200 OK`: Successful GET/PATCH request
- `201 Created`: Successful POST request
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Missing or invalid authentication
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

---

## Testing the API

### Using the Interactive Docs

FastAPI provides interactive API documentation:

1. Start the server: `uvicorn app.main:app --reload`
2. Visit: http://localhost:8000/api/v1/docs
3. Click "Authorize" and enter your JWT token
4. Test endpoints directly in the browser

### Using curl

1. Get a token:
```bash
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=password" \
  | jq -r '.access_token')
```

2. Use the token:
```bash
curl -X GET "http://localhost:8000/api/v1/insights/summary" \
  -H "Authorization: Bearer $TOKEN"
```

---

## Next Steps

1. **Frontend Integration**: Use these endpoints in the React frontend
2. **WebSocket Support**: Add real-time updates (future sprint)
3. **Rate Limiting**: Implement rate limiting for production
4. **Caching**: Add Redis caching for frequently accessed data
5. **Monitoring**: Set up API monitoring and logging

---

## Support

For issues or questions:
- Check the interactive docs at `/api/v1/docs`
- Review the OpenAPI schema at `/api/v1/openapi.json`
- See the main README.md for setup instructions