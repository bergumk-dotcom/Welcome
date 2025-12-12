# Performance Tuning Guide

This guide covers performance optimization strategies and best practices for the Fluffy Rabbit Hug backend in production.

## Table of Contents

1. [Performance Monitoring](#performance-monitoring)
2. [Database Optimization](#database-optimization)
3. [Caching Strategies](#caching-strategies)
4. [API Performance](#api-performance)
5. [Resource Management](#resource-management)
6. [Load Testing](#load-testing)

## Performance Monitoring

### Key Metrics to Monitor

#### Application Metrics (Prometheus)

```bash
# Request rate
rate(http_requests_total[5m])

# Request duration (95th percentile)
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Error rate
rate(application_errors_total[5m])

# Database query duration
histogram_quantile(0.95, rate(db_query_duration_seconds_bucket[5m]))

# Cache hit rate
rate(cache_operations_total{status="success"}[5m]) / rate(cache_operations_total[5m])
```

#### System Metrics

```bash
# CPU usage
docker stats backend --no-stream

# Memory usage
docker stats backend --no-stream --format "{{.MemUsage}}"

# Disk I/O
iostat -x 1
```

### Slow Query Monitoring

```python
from app.db.optimization import query_monitor

# Get slow queries
slow_queries = query_monitor.get_slow_queries()
for query in slow_queries:
    print(f"Query: {query['query']}")
    print(f"Avg time: {query['avg_time']:.2f}s")
    print(f"Count: {query['count']}")
```

## Database Optimization

### Connection Pool Tuning

Adjust based on your workload:

```python
# For high-concurrency workloads
DATABASE_POOL_SIZE=30
DATABASE_MAX_OVERFLOW=20

# For low-concurrency workloads
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=5
```

### Query Optimization

#### Use Eager Loading

```python
from sqlalchemy.orm import joinedload, selectinload

# Bad: N+1 queries
users = await db.query(User).all()
for user in users:
    print(user.partners)  # Separate query for each user

# Good: Single query with join
users = await db.query(User).options(
    joinedload(User.partners)
).all()

# Good: Two queries total (better for large collections)
users = await db.query(User).options(
    selectinload(User.partners)
).all()
```

#### Add Indexes

```python
# Check for missing indexes
from app.db.optimization import index_analyzer

async with AsyncSessionLocal() as db:
    missing = await index_analyzer.find_missing_indexes(db)
    for idx in missing:
        print(f"Recommended: {idx['recommendation']}")
```

#### Use Pagination

```python
from app.db.optimization import QueryOptimizer

# Add pagination to queries
query = db.query(Partner)
query = QueryOptimizer.add_pagination(query, page=1, page_size=20)
```

### Database Maintenance

```bash
# Run VACUUM ANALYZE weekly
docker-compose exec postgres psql -U postgres -d fluffy_rabbit_hug -c "VACUUM ANALYZE"

# Check table bloat
docker-compose exec postgres psql -U postgres -d fluffy_rabbit_hug -c "
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_stat_user_tables
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
LIMIT 10;
"
```

## Caching Strategies

### Cache Configuration

```python
# Adjust TTL based on data volatility
from app.core.cache import cached

# Frequently changing data (short TTL)
@cached(prefix="live_data", ttl=60)  # 1 minute
async def get_live_data():
    pass

# Rarely changing data (long TTL)
@cached(prefix="static_data", ttl=3600)  # 1 hour
async def get_static_data():
    pass
```

### Cache Warming

```python
from app.core.cache import warm_common_queries

# Warm cache on startup
await warm_common_queries()
```

### Cache Invalidation

```python
from app.core.cache import cache_invalidate

# Invalidate cache after updates
@cache_invalidate(prefix="user:*")
async def update_user(user_id: int, data: dict):
    return await db.update_user(user_id, data)
```

### Monitor Cache Performance

```bash
# Check cache hit rate
curl http://localhost:8000/metrics | grep cache_operations_total

# Check Redis memory usage
docker-compose exec redis redis-cli info memory

# Check cache keys
docker-compose exec redis redis-cli --scan --pattern "user:*"
```

## API Performance

### Rate Limiting Tuning

Adjust rate limits based on usage patterns:

```python
from app.core.rate_limit import RateLimitConfig

# For high-traffic endpoints
RateLimitConfig.API_READ = "200/minute"

# For expensive operations
RateLimitConfig.AI_PROCESSING = "5/minute"
```

### Response Compression

Compression is automatic for responses > 500 bytes. Adjust if needed:

```python
from app.middleware.performance import CompressionMiddleware

app.add_middleware(
    CompressionMiddleware,
    minimum_size=1000,  # Only compress responses > 1KB
    compresslevel=6     # Balance between speed and compression
)
```

### Async Operations

Use async for I/O-bound operations:

```python
# Bad: Blocking operations
def get_data():
    response = requests.get(url)  # Blocks
    return response.json()

# Good: Async operations
async def get_data():
    async with httpx.AsyncClient() as client:
        response = await client.get(url)  # Non-blocking
        return response.json()
```

### Background Tasks

Use Celery for long-running tasks:

```python
from app.tasks.ai_processing import process_sentiment

# Don't block the request
@router.post("/analyze")
async def analyze_text(text: str):
    # Queue task
    task = process_sentiment.delay(text)
    return {"task_id": task.id}

# Check status later
@router.get("/analyze/{task_id}")
async def get_analysis(task_id: str):
    task = AsyncResult(task_id)
    return {"status": task.status, "result": task.result}
```

## Resource Management

### Memory Optimization

#### Monitor Memory Usage

```bash
# Check application memory
docker stats backend --no-stream --format "{{.MemUsage}}"

# Check Python memory
docker-compose exec backend python -c "
import psutil
process = psutil.Process()
print(f'Memory: {process.memory_info().rss / 1024 / 1024:.2f} MB')
"
```

#### Reduce Memory Usage

```python
# Use generators for large datasets
def get_large_dataset():
    for item in db.query(Model).yield_per(1000):
        yield item

# Clear SQLAlchemy session periodically
async def process_large_batch():
    for i, item in enumerate(items):
        await process_item(item)
        if i % 1000 == 0:
            await db.commit()
            db.expire_all()  # Clear session cache
```

### CPU Optimization

#### Worker Configuration

```bash
# Adjust Gunicorn workers based on CPU cores
# Formula: (2 x CPU cores) + 1
WORKERS=9  # For 4 CPU cores

# Update Dockerfile CMD
CMD ["gunicorn", "app.main:app", "--workers", "9", ...]
```

#### Async Workers

```bash
# Use async workers for I/O-bound workloads
CMD ["gunicorn", "app.main:app", 
     "--worker-class", "uvicorn.workers.UvicornWorker",
     "--workers", "4"]
```

### Connection Limits

```python
# Limit concurrent connections
from app.middleware.performance import ResponseSizeLimitMiddleware

app.add_middleware(
    ResponseSizeLimitMiddleware,
    max_size=10 * 1024 * 1024  # 10MB max response
)
```

## Load Testing

### Using Apache Bench

```bash
# Test basic endpoint
ab -n 1000 -c 10 http://localhost:8000/health

# Test with authentication
ab -n 1000 -c 10 -H "Authorization: Bearer TOKEN" http://localhost:8000/api/v1/partners
```

### Using Locust

Create `locustfile.py`:

```python
from locust import HttpUser, task, between

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        # Login
        response = self.client.post("/api/v1/auth/login", json={
            "email": "test@example.com",
            "password": "password"
        })
        self.token = response.json()["access_token"]
    
    @task(3)
    def get_partners(self):
        self.client.get(
            "/api/v1/partners",
            headers={"Authorization": f"Bearer {self.token}"}
        )
    
    @task(1)
    def get_investments(self):
        self.client.get(
            "/api/v1/investments",
            headers={"Authorization": f"Bearer {self.token}"}
        )
```

Run load test:

```bash
locust -f locustfile.py --host=http://localhost:8000
```

### Performance Targets

| Metric | Target | Acceptable |
|--------|--------|------------|
| Response time (p95) | < 200ms | < 500ms |
| Response time (p99) | < 500ms | < 1000ms |
| Throughput | > 1000 req/s | > 500 req/s |
| Error rate | < 0.1% | < 1% |
| CPU usage | < 70% | < 85% |
| Memory usage | < 70% | < 85% |
| Cache hit rate | > 80% | > 60% |

## Performance Checklist

### Before Deployment

- [ ] Run load tests
- [ ] Check slow queries
- [ ] Verify cache hit rate
- [ ] Monitor memory usage
- [ ] Test with production data volume
- [ ] Verify connection pool settings
- [ ] Check external API latency
- [ ] Test failover scenarios

### After Deployment

- [ ] Monitor response times
- [ ] Check error rates
- [ ] Verify cache performance
- [ ] Monitor database connections
- [ ] Check memory leaks
- [ ] Review slow query logs
- [ ] Verify rate limiting
- [ ] Monitor external API usage

### Regular Maintenance

- [ ] Weekly: Run VACUUM ANALYZE
- [ ] Weekly: Review slow queries
- [ ] Weekly: Check cache hit rate
- [ ] Monthly: Review and optimize indexes
- [ ] Monthly: Check for unused indexes
- [ ] Monthly: Review connection pool settings
- [ ] Quarterly: Load test with increased traffic
- [ ] Quarterly: Review and update rate limits

## Troubleshooting Performance Issues

### High Response Times

1. Check slow queries:
```python
from app.db.optimization import query_monitor
print(query_monitor.get_slow_queries())
```

2. Check cache hit rate:
```bash
curl http://localhost:8000/metrics | grep cache
```

3. Check external API latency:
```bash
curl http://localhost:8000/metrics | grep external_api
```

### High Memory Usage

1. Check for memory leaks:
```bash
docker stats backend --no-stream
```

2. Check SQLAlchemy session:
```python
# Add to endpoints
print(f"Session objects: {len(db.identity_map)}")
```

3. Clear caches:
```bash
docker-compose exec redis redis-cli FLUSHDB
```

### High CPU Usage

1. Check worker count:
```bash
docker-compose exec backend ps aux | grep gunicorn
```

2. Profile code:
```python
import cProfile
cProfile.run('your_function()')
```

3. Check for CPU-intensive operations:
```bash
docker-compose exec backend py-spy top --pid 1
```

## Best Practices

1. **Always use async/await** for I/O operations
2. **Cache frequently accessed data** with appropriate TTL
3. **Use connection pooling** for all external services
4. **Add indexes** for frequently queried columns
5. **Use pagination** for large result sets
6. **Monitor performance metrics** continuously
7. **Run load tests** before major releases
8. **Profile slow endpoints** regularly
9. **Use background tasks** for expensive operations
10. **Keep dependencies updated** for performance improvements