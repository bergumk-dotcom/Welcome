# Backend Development Plan: Market Intelligence & Social Monitoring Platform

## 1. Executive Summary
This document outlines the technical architecture, database design, and development roadmap for the backend of the Market Intelligence & Social Monitoring Dashboard. The backend is designed to support high-throughput data ingestion, real-time AI processing (sentiment analysis, risk detection), and low-latency data delivery to the frontend dashboard.

**Core Technical Objectives:**
*   **Scalable Data Ingestion:** Robust pipeline to crawl/consume data from multiple social platforms and news sources every 5 minutes.
*   **Real-time Intelligence:** Integrated AI/ML pipeline to classify sentiment, detect risks, and identify trends immediately upon data ingestion.
*   **High-Performance API:** Sub-500ms response times for complex analytical queries using optimized indexing and caching.
*   **Secure & Compliant:** Enterprise-grade security (RBAC, Encryption) to meet SOC 2 and GDPR requirements.

---

## 2. System Architecture

### 2.1 Technology Stack
We have selected a Python-centric stack to unify the web API and Data Science/ML components, reducing context switching and simplifying the deployment pipeline.

*   **Core Framework:** **FastAPI (Python)**
    *   *Why:* Native async support for high-concurrency scraping/IO; Pydantic for robust data validation; seamless integration with AI/ML libraries.
*   **Task Queue:** **Celery + Redis**
    *   *Why:* Handling background scraping jobs, ML inference tasks, and scheduled reports.
*   **Databases:**
    *   **Primary (Relational):** **PostgreSQL** - For structured data (Users, Tenants, Alerts, Defined Risks, Configurations).
    *   **Search & Analytics (NoSQL):** **Elasticsearch** (or OpenSearch) - For storing millions of social mentions, articles, and enabling full-text search/aggregation.
*   **Caching:** **Redis** - For API response caching and real-time Pub/Sub for WebSocket events.
*   **AI/ML:** **Hugging Face Transformers / PyTorch** - For local inference of sentiment and entity extraction models.

### 2.2 High-Level Architecture
```mermaid
graph TD
    Client[Frontend SPA]
    LB[Load Balancer]
    API[FastAPI Gateway]
    WS[WebSocket Manager]
    
    subgraph "Data Storage"
        PG[(PostgreSQL)]
        ES[(Elasticsearch)]
        Redis[(Redis Cache)]
    end
    
    subgraph "Background Workers"
        Q[Celery Queue]
        Crawler[Crawler Service]
        ML[AI/ML Engine]
        Notifier[Notification Service]
    end
    
    Client -- REST --> LB
    Client -- Socket.IO --> LB
    LB --> API
    API --> PG
    API --> ES
    API --> Redis
    
    API -- Enqueue Task --> Q
    Q --> Crawler
    Q --> ML
    Q --> Notifier
    
    Crawler -- Raw Data --> ES
    Crawler -- Trigger Analysis --> Q
    ML -- Enriched Data --> ES
    ML -- Risk Alert --> Notifier
    Notifier --> WS
    WS --> Client
```

---

## 3. Core Services & Implementation Details

### 3.1 Data Ingestion Service (The "Crawler")
*   **Responsibility:** Fetch data from Twitter/X, LinkedIn, Reddit, News APIs.
*   **Strategy:** Hybrid approach.
    *   *Official APIs:* Priority for stability (e.g., Reddit API, NewsAPI).
    *   *Headless Browsing:* Playwright/Selenium for sites with limited API access (fallback).
*   **Scheduling:** Celery Beat for periodic tasks (5-minute intervals).
*   **Deduplication:** Check content hash against Redis bloom filter before processing.

### 3.2 AI & Intelligence Engine
*   **Pipeline:**
    1.  **Text Cleaning:** Remove HTML tags, normalize unicode.
    2.  **Language Detection:** `langdetect` library.
    3.  **Sentiment Analysis:** Fine-tuned BERT model (Multilingual) to output Positive/Negative/Neutral + Confidence Score.
    4.  **NER (Named Entity Recognition):** Extract Competitor Names, Products, Locations.
    5.  **Risk Classifier:** Custom classifier trained to flag "Compliance", "Privacy", "Reputation" risks based on keywords and semantic context.
    6.  **Trend Forecasting:** Time-series analysis (using libraries like Prophet or ARIMA) to predict 7-day sentiment and volume trends.

### 3.3 Notification Service
*   **Triggers:** 
    *   Sentiment Score drops below threshold (-0.5).
    *   Risk detected with "Critical" severity.
    *   Competitor mention volume spike (> 200% over 1h avg).
*   **Channels:**
    *   **In-App:** Push to Redis Pub/Sub -> WebSocket.
    *   **External:** SMTP (Email), Webhooks (Slack/Teams).

---

## 4. Database Schema Design

### 4.1 PostgreSQL (Relational)

**Users & Auth**
*   `users`: id, email, password_hash, role (admin/product_owner/ops), last_login
*   `organizations`: id, name, subscription_tier

**Configuration**
*   `monitored_keywords`: id, term, category (competitor/brand/industry), active
*   `alert_rules`: id, user_id, metric (sentiment/volume), threshold, channel

**Business Logic**
*   `partners`: id, name, alignment_score, last_audit
*   `partner_metrics`: id, partner_id, date, satisfaction_score, engagement_level (For trend analysis)
*   `ai_investments`: id, company_name, investment_type, amount, date, description, opportunity_score
*   `risks`: id, source_mention_id, severity, assigned_to_user_id, status (open/resolved)

### 4.2 Elasticsearch (Document Store)

**Index: `social_mentions`**
```json
{
  "id": "unique_hash",
  "content": "Full text of the tweet/post",
  "platform": "twitter",
  "author": "handle",
  "timestamp": "2025-12-01T10:00:00Z",
  "metrics": {
    "likes": 50,
    "shares": 10
  },
  "analysis": {
    "sentiment_label": "negative",
    "sentiment_score": -0.85,
    "entities": ["CompetitorX", "AI Ethics"],
    "risk_flags": ["compliance_warning"]
  }
}
```

---

## 5. API Specification

### 5.1 Endpoints (REST)

**Market & Social Insights**
*   `GET /api/v1/insights/trends?range=7d`: Aggregated trend data for charts.
*   `GET /api/v1/mentions?filter=...`: Paginated list of mentions from Elasticsearch.
*   `GET /api/v1/mentions/{id}/analysis`: Detailed AI breakdown of a specific post.

**Global Search**
*   `GET /api/v1/search`: Unified search across mentions, risks, partners, and investments.

**Competitors**
*   `GET /api/v1/competitors/{id}/comparison`: Compare internal brand vs. competitor metrics.

**Partners**
*   `GET /api/v1/partners`: List all partners with high-level alignment scores.
*   `GET /api/v1/partners/{id}/metrics`: Detailed alignment and satisfaction metrics history.

**AI Investment Intelligence**
*   `GET /api/v1/investments`: List tracked AI investments and opportunities.
*   `GET /api/v1/investments/trends`: Aggregate investment data over time.

**Risks**
*   `GET /api/v1/risks`: List active risks.
*   `PATCH /api/v1/risks/{id}`: Update status (e.g., Acknowledge/Resolve).

**Exports**
*   `GET /api/v1/reports/export`: Trigger async job to generate PDF/CSV (returns job_id).

**Configuration**
*   `POST /api/v1/config/keywords`: Add new terms to track.

### 5.2 Real-time (WebSocket)
*   **Endpoint:** `ws://api/ws/notifications`
*   **Events:**
    *   `new_mention`: Payload with snippet and sentiment.
    *   `alert_trigger`: Critical system alert.

---

## 6. Security & Infrastructure

### 6.1 Security
*   **Authentication:** JWT (JSON Web Tokens) with expiration.
*   **RBAC:** Middleware to check scopes (e.g., `write:config` only for Admins).
*   **Data Protection:**
    *   Encryption at Rest (AES-256 for DB volumes).
    *   TLS 1.3 for all data in transit.

### 6.2 Performance Optimization
*   **Caching Strategy:** Cache complex aggregation results (e.g., "Weekly Sentiment Trend") in Redis for 5 minutes.
*   **Database Indexing:** Composite indexes on PostgreSQL (status + assignee).
*   **Rate Limiting:** `slowapi` implementation to prevent scraper abuse on our API.

### 6.3 Deployment
*   **Containerization:** Docker & Docker Compose.
*   **CI/CD:** GitHub Actions -> AWS ECS or DigitalOcean App Platform.

---

## 7. Development Phases

### Phase 1: Foundation (Weeks 1-2)
*   Setup FastAPI project structure.
*   Configure PostgreSQL and Elasticsearch connections.
*   Implement User Auth (JWT).

### Phase 2: Ingestion & Analysis (Weeks 3-4)
*   Build Basic Scraper/Ingestion for NewsAPI (mock social data if API access restricted).
*   Implement basic Sentiment Analysis model integration.
*   Create `social_mentions` index and storage logic.

### Phase 3: Dashboard API (Weeks 5-6)
*   Build Aggregation Endpoints for charts.
*   Implement WebSocket for real-time feed.

### Phase 4: Risk & Advanced Features (Weeks 7-8)
*   Implement Risk Classification logic.
*   Build Alerting/Notification system.
*   Finalize Partner Alignment module.
*   Implement AI Investment Intelligence data collection and endpoints.
