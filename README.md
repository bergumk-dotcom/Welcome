# Fluffy Rabbit Hug - Market Intelligence Platform

**Market Intelligence & Social Monitoring Dashboard**

Welcome to the **Fluffy Rabbit Hug** project (internal codename). This is a comprehensive, AI-powered platform designed to provide real-time market insights, social sentiment analysis, partner alignment tracking, and automated risk detection.

![Status](https://img.shields.io/badge/Status-Phase_Three_Complete-green)
![Version](https://img.shields.io/badge/Version-3.0.0-blue)

---

## 📚 Documentation Index

*   **[Quick Start Guide](QUICK_START.md)**: **Start Here!** Setup from scratch.
*   **[E2E Testing Guide](E2E_TESTING.md)**: How to verify the complete system flow.
*   **[Integration Checklist](INTEGRATION_CHECKLIST.md)**: Detailed tracking of backend-frontend integration.
*   **[Frontend Integration Guide](frontend/PHASE_THREE_INTEGRATION.md)**: Implementation guide for remaining Phase Three frontend features.
*   **[Phase Three Master Doc](PHASE_THREE_COMPLETE.md)**: Overview of completed Phase Three features.
*   **[Development Guide](DEVELOPMENT.md)**: Instructions for local environment, coding standards, and testing.
*   **[Deployment Guide](DEPLOYMENT.md)**: Production deployment checklist.

---

## ✨ Features

### Phase Three (Completed)
*   **Real-Time Updates**: WebSocket-based push notifications for immediate data delivery.
*   **Enterprise Security**: Granular Role-Based Access Control (RBAC) with detailed Audit Logging.
*   **Smart Notifications**: Multi-channel alert system (Email & In-App) with configurable rules engine.
*   **Advanced Data Collection**: Configurable keywords, sources, and rate limiting.

### Phase Two (Completed)
*   **AI-Powered Insights**: Sentiment analysis and topic modeling on social data.
*   **Risk Detection**: Automated flagging of potential compliance or reputational risks.
*   **Partner Alignment**: Tracking metrics and alignment scores for strategic partners.
*   **Investment Discovery**: AI identification of potential investment opportunities.

---

## 🚀 Quick Start

For detailed instructions, see the **[Quick Start Guide](QUICK_START.md)**.

### Fast Track
```bash
# 1. Start Backend Services
cd backend
docker-compose up -d

# 2. Start Backend API
# (Ensure venv is active and dependencies installed)
uvicorn app.main:app --reload

# 3. Start Frontend
cd ../frontend
pnpm dev
```

Visit **http://localhost:5173** to access the dashboard.
API Docs: **http://localhost:8000/docs**

---

## 🏗️ Architecture Overview

The platform is built on a modern, scalable stack:

*   **Frontend:** React, TypeScript, Tailwind CSS, Recharts
*   **Backend:** FastAPI (Python), SQLAlchemy, Pydantic
*   **AI/ML:** PyTorch, Transformers (Hugging Face), Scikit-learn
*   **Data:** PostgreSQL (Relational), Elasticsearch (Search/NoSQL), Redis (Cache)
*   **Real-time:** WebSocket (Starlette/FastAPI)
*   **Async:** Celery Workers for background tasks

---

## 🔍 Integration Status

| Module | Backend | Frontend | Status |
|--------|---------|----------|--------|
| **Authentication** | ✅ | ✅ | Integrated |
| **Market Insights** | ✅ | ✅ | Integrated |
| **Risk Management** | ✅ | ✅ | Integrated |
| **Partners** | ✅ | ✅ | Integrated |
| **Investments** | ✅ | ✅ | Integrated |
| **Notifications** | ✅ | ⚠️ | Partial (API connected, WS pending) |
| **Admin System** | ✅ | ❌ | Backend ready, Frontend pending |
| **Data Collection** | ✅ | ❌ | Backend ready, Frontend pending |

See **[INTEGRATION_CHECKLIST.md](INTEGRATION_CHECKLIST.md)** for details.

---

## 🤝 Troubleshooting

Common issues and solutions:

*   **WebSocket Connection Failed**: Check if `http` vs `ws` protocol is correct and if the token is included in query params.
*   **Elasticsearch Errors**: Ensure the ES container is healthy (`docker-compose ps`) and indexes are created.
*   **Permission Denied**: Check your user role (`/api/v1/auth/me`) and ensure you have the required scope.

---

## 📦 Deployment

For production deployment instructions, including environment configuration and security best practices, please refer to the [Deployment Guide](DEPLOYMENT.md).