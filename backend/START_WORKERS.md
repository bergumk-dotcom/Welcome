# Quick Start Guide: Celery Workers

## Using Docker (Recommended)

### Start All Services
```bash
cd backend
docker-compose up -d
```

This starts:
- PostgreSQL
- Redis
- Elasticsearch
- Celery Worker
- Celery Beat (scheduler)
- Flower (monitoring UI)

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f celery-worker
docker-compose logs -f celery-beat
```

### Stop Services
```bash
docker-compose down
```

### Access Monitoring
- Flower UI: http://localhost:5555

---

## Local Development (Without Docker)

### Prerequisites
1. PostgreSQL running on localhost:5432
2. Redis running on localhost:6379
3. Elasticsearch running on localhost:9200

### Terminal 1: Start Celery Worker
```bash
cd backend
celery -A worker.celery_app worker --loglevel=info --concurrency=4
```

### Terminal 2: Start Celery Beat (Scheduler)
```bash
cd backend
celery -A worker.celery_app beat --loglevel=info
```

### Terminal 3: Start Flower (Optional - Monitoring)
```bash
cd backend
celery -A worker.celery_app flower --port=5555
```

Then open: http://localhost:5555

---

## Testing Tasks Manually

### Python Shell
```python
from app.tasks.data_collection import process_keyword, fetch_data_batch
from app.tasks.ai_processing import analyze_content

# Process a keyword
result = process_keyword.delay("OpenAI", partner_id=1)
print(f"Task ID: {result.id}")
print(f"Status: {result.status}")

# Trigger batch collection
batch_result = fetch_data_batch.delay()
print(f"Batch Task ID: {batch_result.id}")

# Analyze content
analysis = analyze_content.delay(
    content="OpenAI releases new AI model with improved capabilities",
    content_type="article",
    keyword="OpenAI",
    partner_id=1,
    metadata={"source": "TechCrunch"}
)
print(f"Analysis Task ID: {analysis.id}")
```

### Check Task Status
```python
from celery.result import AsyncResult
from app.core.celery_app import celery_app

result = AsyncResult(task_id, app=celery_app)
print(f"Status: {result.status}")
print(f"Result: {result.result}")
```

---

## Common Commands

### Purge All Tasks
```bash
celery -A worker.celery_app purge
```

### Inspect Active Tasks
```bash
celery -A worker.celery_app inspect active
```

### Inspect Registered Tasks
```bash
celery -A worker.celery_app inspect registered
```

### Check Worker Stats
```bash
celery -A worker.celery_app inspect stats
```

---

## Troubleshooting

### Worker not starting?
1. Check Redis: `redis-cli ping`
2. Check Python path: `echo $PYTHONPATH`
3. Check imports: `python -c "from app.core.celery_app import celery_app"`

### Tasks not executing?
1. Check worker logs
2. Verify task is registered: `celery -A worker.celery_app inspect registered`
3. Check Redis for queued tasks: `redis-cli KEYS celery*`

### Out of memory?
1. Reduce concurrency: `--concurrency=2`
2. Restart worker periodically: `--max-tasks-per-child=100`

---

## Production Deployment

### Systemd Service (Linux)

Create `/etc/systemd/system/celery-worker.service`:
```ini
[Unit]
Description=Celery Worker
After=network.target

[Service]
Type=forking
User=www-data
Group=www-data
WorkingDirectory=/path/to/backend
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/celery -A worker.celery_app worker --loglevel=info --concurrency=4 --detach
ExecStop=/path/to/venv/bin/celery -A worker.celery_app control shutdown
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable celery-worker
sudo systemctl start celery-worker
sudo systemctl status celery-worker
```

### Supervisor (Alternative)

Create `/etc/supervisor/conf.d/celery.conf`:
```ini
[program:celery-worker]
command=/path/to/venv/bin/celery -A worker.celery_app worker --loglevel=info --concurrency=4
directory=/path/to/backend
user=www-data
autostart=true
autorestart=true
stdout_logfile=/var/log/celery/worker.log
stderr_logfile=/var/log/celery/worker.err.log

[program:celery-beat]
command=/path/to/venv/bin/celery -A worker.celery_app beat --loglevel=info
directory=/path/to/backend
user=www-data
autostart=true
autorestart=true
stdout_logfile=/var/log/celery/beat.log
stderr_logfile=/var/log/celery/beat.err.log
```

Reload supervisor:
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start celery-worker
sudo supervisorctl start celery-beat