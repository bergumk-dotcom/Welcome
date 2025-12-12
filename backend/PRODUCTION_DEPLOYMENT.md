# Production Deployment Guide

This guide covers deploying the Fluffy Rabbit Hug backend to production with all optimizations and hardening features enabled.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Environment Setup](#environment-setup)
3. [Deployment Process](#deployment-process)
4. [Monitoring & Observability](#monitoring--observability)
5. [Performance Optimization](#performance-optimization)
6. [Security Hardening](#security-hardening)
7. [Backup & Recovery](#backup--recovery)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **OS**: Ubuntu 20.04+ or similar Linux distribution
- **CPU**: 4+ cores recommended
- **RAM**: 8GB+ recommended
- **Storage**: 50GB+ SSD recommended
- **Docker**: 20.10+
- **Docker Compose**: 2.0+

### Required Services

- PostgreSQL 14+
- Redis 7+
- Elasticsearch 8+
- Nginx (for reverse proxy)

### Required Accounts

- Sentry account (for error tracking)
- Email service (SMTP)
- External API keys (NewsAPI, Twitter, Reddit)

## Environment Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd fluffy-rabbit-hug/backend
```

### 2. Create Environment File

Create `.env.production` with the following variables:

```bash
# Environment
ENVIRONMENT=production
DEBUG=False

# Security
SECRET_KEY=<generate-strong-secret-key>
JWT_SECRET_KEY=<generate-strong-jwt-secret>
ALLOWED_HOSTS=api.yourdomain.com
CORS_ORIGINS=https://yourdomain.com

# Database
DATABASE_URL=postgresql+asyncpg://user:password@postgres:5432/fluffy_rabbit_hug
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# Redis
REDIS_URL=redis://redis:6379/0
REDIS_MAX_CONNECTIONS=50

# Elasticsearch
ELASTICSEARCH_URL=http://elasticsearch:9200

# Monitoring
SENTRY_DSN=<your-sentry-dsn>
LOG_LEVEL=INFO

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=<your-email>
SMTP_PASSWORD=<your-password>
SMTP_FROM=noreply@yourdomain.com

# External APIs
NEWSAPI_KEY=<your-newsapi-key>
TWITTER_API_KEY=<your-twitter-key>
TWITTER_API_SECRET=<your-twitter-secret>
REDDIT_CLIENT_ID=<your-reddit-client-id>
REDDIT_CLIENT_SECRET=<your-reddit-secret>

# Feature Flags
FEATURE_AI_PROCESSING=true
FEATURE_WEBSOCKET=true
FEATURE_ANALYTICS=true
FEATURE_NOTIFICATIONS=true
FEATURE_RATE_LIMITING=true
FEATURE_CACHING=true
FEATURE_MONITORING=true
```

### 3. Generate Secrets

```bash
# Generate SECRET_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate JWT_SECRET_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 4. SSL/TLS Certificates

Place SSL certificates in `/etc/nginx/ssl/`:

```bash
sudo mkdir -p /etc/nginx/ssl
sudo cp fullchain.pem /etc/nginx/ssl/
sudo cp privkey.pem /etc/nginx/ssl/
sudo cp chain.pem /etc/nginx/ssl/
```

## Deployment Process

### 1. Validate Environment

```bash
python3 -c "from app.core.production import EnvironmentValidator; EnvironmentValidator.validate_or_exit()"
```

### 2. Build Docker Images

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml build
```

### 3. Run Database Migrations

```bash
docker-compose run --rm backend alembic upgrade head
```

### 4. Deploy Application

```bash
./scripts/deploy.sh production
```

The deployment script will:
- Create a backup
- Pull latest code
- Build Docker images
- Run migrations
- Start services
- Run health checks
- Clean up old images

### 5. Verify Deployment

```bash
./scripts/health_check.sh
```

## Monitoring & Observability

### Sentry Error Tracking

Sentry is automatically configured for error tracking. View errors at:
- https://sentry.io/organizations/your-org/issues/

### Prometheus Metrics

Access metrics at:
- http://localhost:8000/metrics

Key metrics:
- `http_requests_total` - Total HTTP requests
- `http_request_duration_seconds` - Request duration
- `db_query_duration_seconds` - Database query duration
- `cache_operations_total` - Cache operations
- `external_api_calls_total` - External API calls

### Health Checks

- **Basic Health**: `GET /health`
- **Liveness**: `GET /health/live`
- **Readiness**: `GET /health/ready`
- **Detailed**: `GET /health/detailed` (requires admin auth)
- **Dependencies**: `GET /health/dependencies` (requires admin auth)

### Logging

Logs are in JSON format for production:

```bash
# View logs
docker-compose logs -f backend

# Filter by level
docker-compose logs backend | jq 'select(.level=="ERROR")'

# Filter by user
docker-compose logs backend | jq 'select(.user_id==123)'
```

## Performance Optimization

### Caching

Redis caching is enabled by default with:
- 5-minute default TTL
- Automatic cache invalidation
- Cache warming for common queries

Usage in code:
```python
from app.core.cache import cached

@cached(prefix="user", ttl=600)
async def get_user(user_id: int):
    return await db.get_user(user_id)
```

### Database Optimization

Performance indexes are automatically applied via migration `005_add_performance_indexes.py`.

Monitor slow queries:
```python
from app.db.optimization import query_monitor
slow_queries = query_monitor.get_slow_queries()
```

### Rate Limiting

Rate limiting is configured per endpoint:
- Auth endpoints: 5 requests/minute
- API read: 100 requests/minute
- API write: 30 requests/minute

### Connection Pooling

Database connection pool:
- Pool size: 20 connections
- Max overflow: 10 connections
- Pool timeout: 30 seconds
- Pool recycle: 1 hour

## Security Hardening

### Security Headers

All responses include:
- `Strict-Transport-Security` (HSTS)
- `X-Frame-Options: DENY`
- `X-Content-Type-Options: nosniff`
- `X-XSS-Protection: 1; mode=block`
- `Content-Security-Policy`
- `Referrer-Policy`

### CORS Configuration

CORS is restricted to allowed origins only in production.

### Request Validation

- Maximum request size: 10MB
- Suspicious pattern detection
- User agent filtering
- IP whitelisting for admin endpoints

### Audit Logging

All security-relevant actions are logged:
- Authentication attempts
- Admin actions
- Resource modifications

## Backup & Recovery

### Create Backup

```bash
./scripts/backup.sh [backup_name]
```

Backups include:
- PostgreSQL database
- Redis data
- Elasticsearch indices

Backups are stored in `backend/backups/` and retained for 7 days.

### Restore Backup

```bash
./scripts/restore.sh backup_name
```

The restore process:
1. Creates a safety backup
2. Stops the application
3. Restores the database
4. Restarts the application
5. Runs health checks

### Automated Backups

Set up a cron job for daily backups:

```bash
# Add to crontab
0 2 * * * cd /path/to/backend && ./scripts/backup.sh daily_backup_$(date +\%Y\%m\%d)
```

## Troubleshooting

### Application Won't Start

1. Check logs:
```bash
docker-compose logs backend
```

2. Verify environment variables:
```bash
docker-compose config
```

3. Check database connectivity:
```bash
docker-compose exec backend python -c "from app.db.session import engine; engine.connect()"
```

### High Memory Usage

1. Check connection pool:
```bash
curl http://localhost:8000/health/detailed
```

2. Monitor metrics:
```bash
curl http://localhost:8000/metrics | grep memory
```

3. Adjust pool size in `.env`:
```bash
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=5
```

### Slow Response Times

1. Check slow queries:
```bash
docker-compose exec backend python -c "from app.db.optimization import query_monitor; print(query_monitor.get_slow_queries())"
```

2. Verify cache hit rate:
```bash
curl http://localhost:8000/metrics | grep cache
```

3. Check external API latency:
```bash
curl http://localhost:8000/metrics | grep external_api
```

### Database Connection Issues

1. Check PostgreSQL status:
```bash
docker-compose ps postgres
```

2. Test connection:
```bash
docker-compose exec postgres psql -U postgres -d fluffy_rabbit_hug -c "SELECT 1"
```

3. Check connection pool:
```bash
docker-compose exec postgres psql -U postgres -c "SELECT count(*) FROM pg_stat_activity"
```

### Redis Connection Issues

1. Check Redis status:
```bash
docker-compose ps redis
```

2. Test connection:
```bash
docker-compose exec redis redis-cli ping
```

3. Check memory usage:
```bash
docker-compose exec redis redis-cli info memory
```

## Maintenance

### Update Dependencies

```bash
# Update requirements.txt
pip install --upgrade -r requirements.txt

# Rebuild images
docker-compose build

# Deploy
./scripts/deploy.sh production
```

### Database Maintenance

```bash
# Run VACUUM ANALYZE
docker-compose exec postgres psql -U postgres -d fluffy_rabbit_hug -c "VACUUM ANALYZE"

# Check database size
docker-compose exec postgres psql -U postgres -d fluffy_rabbit_hug -c "SELECT pg_size_pretty(pg_database_size(current_database()))"
```

### Clear Cache

```bash
docker-compose exec redis redis-cli FLUSHDB
```

## Scaling

### Horizontal Scaling

Add more backend instances in `docker-compose.prod.yml`:

```yaml
backend:
  deploy:
    replicas: 3
```

Update Nginx upstream configuration in `nginx.conf`:

```nginx
upstream backend {
    server backend1:8000;
    server backend2:8000;
    server backend3:8000;
}
```

### Vertical Scaling

Increase resources in `docker-compose.prod.yml`:

```yaml
backend:
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 4G
```

## Support

For issues or questions:
- Check logs: `docker-compose logs -f backend`
- Run health checks: `./scripts/health_check.sh`
- Review metrics: `http://localhost:8000/metrics`
- Check Sentry: https://sentry.io