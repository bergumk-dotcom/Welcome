# Deployment Guide

This document provides comprehensive instructions for deploying the **Fluffy Rabbit Hug** platform to a production environment.

## 📋 Production Checklist

Before deploying, ensure you have completed the following:

- [ ] **Security:** Change all default passwords and secret keys.
- [ ] **Environment:** Set `ENVIRONMENT=production` in backend configuration.
- [ ] **Database:** Ensure PostgreSQL is secured and backed up.
- [ ] **SSL/TLS:** Configure HTTPS for both frontend and backend.
- [ ] **CORS:** Update `BACKEND_CORS_ORIGINS` to match your production frontend domain.
- [ ] **Performance:** Tune worker counts for Gunicorn and Celery based on server resources.

---

## 🔧 Environment Configuration

### Backend Variables (`backend/.env`)

| Variable | Description | Example / Default |
|----------|-------------|-------------------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://user:pass@host:5432/db` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `ELASTICSEARCH_URL` | Elasticsearch URL | `http://localhost:9200` |
| `SECRET_KEY` | **CRITICAL:** High-entropy secret for JWT | Generate using `openssl rand -hex 32` |
| `ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES`| Token validity duration | `30` |
| `BACKEND_CORS_ORIGINS` | Allowed frontend origins (CSV) | `https://your-domain.com,https://admin.your-domain.com` |
| `ENVIRONMENT` | Application mode | `production` |
| `MAIL_USERNAME` | SMTP Username | `user@example.com` |
| `MAIL_PASSWORD` | SMTP Password | `app-password-here` |
| `MAIL_SERVER` | SMTP Server Host | `smtp.gmail.com` |
| `MAIL_PORT` | SMTP Port | `587` |

### Frontend Variables (`frontend/.env`)

These variables must be set at **build time**.

| Variable | Description | Example |
|----------|-------------|---------|
| `VITE_API_URL` | Public URL of the Backend API | `https://api.your-domain.com` |
| `NODE_ENV` | Environment mode | `production` |

---

## 🐳 Docker Deployment (Recommended)

The easiest way to deploy is using Docker and Docker Compose.

### 1. Build and Run
On your production server:

```bash
# 1. Clone repository
git clone <repo-url>
cd fluffy-rabbit-hug

# 2. Configure Environment
cp backend/.env.example backend/.env
# EDIT backend/.env with production values

# 3. Build and Start Services
cd backend
docker-compose -f docker-compose.prod.yml up -d --build
```
*(Note: You may need to create a specific `docker-compose.prod.yml` that removes development bindings and uses proper volumes)*

### 2. Database Migrations
After the containers are running, apply the database schema:

```bash
docker-compose exec app alembic upgrade head
```

### 3. Verify Deployment
Check the logs to ensure all services started correctly:
```bash
docker-compose logs -f
```

---

## 🧠 Services Architecture

### Web Server (FastAPI)
The backend runs via `uvicorn` in development, but for production, use `gunicorn` with `uvicorn` workers for better performance.

**Command:**
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:8000
```

### Background Workers (Celery)
Celery handles asynchronous tasks like data scraping and AI analysis.

**Command:**
```bash
celery -A app.core.celery_app worker --loglevel=info
```
*Tip: Run multiple worker processes or containers for high-throughput data processing.*

### Frontend (Nginx)
The React frontend should be built into static files and served via Nginx (or a CDN like CloudFront/Vercel/Netlify).

**Build Command:**
```bash
cd frontend
npm install
npm run build
```
This generates a `dist/` folder. Configure Nginx to serve this folder and rewrite all 404s to `index.html` (for client-side routing).

---

## 🛡️ Security & Infrastructure

### SSL/TLS & WebSockets
Use a reverse proxy (Nginx, Traefik, or AWS ALB) to handle SSL termination. Do not expose the Uvicorn server directly to the internet.

**Nginx WebSocket Configuration:**
To support real-time updates, your Nginx config must upgrade headers for the `/api/v1/ws` endpoint:

```nginx
location /api/v1/ws {
    proxy_pass http://backend:8000;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "Upgrade";
    proxy_set_header Host $host;
}
```

### Firewall
- **Open Ports:** 80 (HTTP), 443 (HTTPS)
- **Internal Only:** 5432 (PostgreSQL), 6379 (Redis), 9200 (Elasticsearch)

### Monitoring
- **Logs:** Centralize logs from Docker containers.
- **Metrics:** Monitor CPU/RAM usage of the AI processing containers, as they can be resource-intensive.
- **Health Check:** Monitor `GET /health` on the backend.

---

## 👤 RBAC & Initial Setup

After deploying the database for the first time, you must initialize the Role-Based Access Control system:

1.  **Run Migrations:** Ensure `alembic upgrade head` has run. This seeds the default roles (Admin, Analyst, Viewer).
2.  **Create First Admin:**
    *   Register a user via the frontend or API.
    *   Access the database directly (via `docker-compose exec db psql ...`).
    *   Find the `id` of the 'Admin' role in the `roles` table.
    *   Update your user's `role_id` to match the Admin role `id`.

## 🔄 Updates & Maintenance

To deploy a new version:

1.  Pull latest code: `git pull origin main`
2.  Rebuild containers: `docker-compose build`
3.  Restart services: `docker-compose up -d`
4.  Run migrations: `docker-compose exec app alembic upgrade head`