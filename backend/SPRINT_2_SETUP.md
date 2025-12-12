# Sprint 2: Data Ingestion and AI Processing Pipeline

## Overview

Sprint 2 implements the data collection and AI processing pipeline using Celery background tasks. This includes:

- Data collection from news and social media sources
- AI-powered sentiment analysis using Hugging Face transformers
- Named Entity Recognition (NER)
- Risk classification
- Elasticsearch indexing
- Automated metric updates

## Architecture

```
┌─────────────────┐
│  Celery Beat    │ ──> Triggers periodic tasks every 15 minutes
└─────────────────┘
         │
         ▼
┌─────────────────┐
│ Data Collection │ ──> Fetches news articles and social mentions
│     Tasks       │
└─────────────────┘
         │
         ▼
┌─────────────────┐
│ Data Processing │ ──> Cleans and deduplicates data
└─────────────────┘
         │
         ▼
┌─────────────────┐
│  AI Processing  │ ──> Sentiment, NER, Risk Classification
│     Tasks       │
└─────────────────┘
         │
         ├──> Elasticsearch (indexed data)
         └──> PostgreSQL (risk entries, metrics)
```

## Components Created

### 1. Services (`backend/app/services/`)

- **news_api.py**: Fetches news articles (currently mock data)
- **social_media.py**: Generates mock social media mentions
- **data_processor.py**: Cleans and deduplicates collected data
- **sentiment_analyzer.py**: Sentiment analysis using DistilBERT
- **entity_extractor.py**: Named Entity Recognition using BERT-NER
- **risk_classifier.py**: Risk classification based on content analysis

### 2. Celery Tasks (`backend/app/tasks/`)

#### Data Collection Tasks:
- `fetch_data_batch()`: Periodic task (every 15 min) to collect data for all keywords
- `process_keyword()`: Process data for a specific keyword
- `collect_partner_data()`: Collect data for all keywords of a partner

#### AI Processing Tasks:
- `analyze_content()`: Run sentiment, NER, and risk analysis on content
- `classify_risk()`: Create Risk entries for high-risk content
- `update_metrics()`: Update partner metrics hourly

### 3. Elasticsearch (`backend/app/db/elasticsearch.py`)

- Client setup with async support
- Index management for social mentions and news articles
- Bulk indexing capabilities
- Search and query functions

### 4. Configuration

- **config.py**: Added Celery, Elasticsearch, and AI model settings
- **celery_app.py**: Celery configuration with task routing and beat schedule
- **worker.py**: Entry point for Celery worker

### 5. Docker Services

- **celery-worker**: Processes background tasks
- **celery-beat**: Schedules periodic tasks
- **flower**: Monitoring UI (http://localhost:5555)

## Setup Instructions

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Update Environment Variables

Add to your `.env` file:

```env
# Existing variables
DATABASE_URL=postgresql+asyncpg://snapdev:snapdev_dev_password@localhost:5432/snapdev
REDIS_URL=redis://localhost:6379/0
ELASTICSEARCH_URL=http://localhost:9200
SECRET_KEY=your-secret-key-here

# New AI/ML settings (optional, defaults are fine)
SENTIMENT_MODEL=distilbert-base-uncased-finetuned-sst-2-english
NER_MODEL=dslim/bert-base-NER
MODEL_CACHE_DIR=./model_cache
USE_GPU=false

# Celery settings (optional, defaults to REDIS_URL)
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### 3. Start Services with Docker Compose

```bash
# Start all services including Celery workers
docker-compose up -d

# Or start specific services
docker-compose up -d postgres redis elasticsearch celery-worker celery-beat flower
```

### 4. Verify Services

```bash
# Check service status
docker-compose ps

# View Celery worker logs
docker-compose logs -f celery-worker

# View Celery beat logs
docker-compose logs -f celery-beat

# Access Flower monitoring UI
open http://localhost:5555
```

## Running Celery Locally (Without Docker)

### Start Celery Worker

```bash
cd backend
celery -A worker.celery_app worker --loglevel=info --concurrency=4
```

### Start Celery Beat (Scheduler)

In a separate terminal:

```bash
cd backend
celery -A worker.celery_app beat --loglevel=info
```

### Start Flower (Monitoring)

In another terminal:

```bash
cd backend
celery -A worker.celery_app flower --port=5555
```

## Testing the Pipeline

### 1. Create Test Data

First, ensure you have partners and keywords in the database:

```python
# Run the seed script (if available) or create manually via API
python scripts/seed_data.py
```

### 2. Trigger Manual Data Collection

You can trigger tasks manually using Python:

```python
from app.tasks.data_collection import process_keyword, fetch_data_batch

# Process a specific keyword
result = process_keyword.delay("OpenAI", partner_id=1)
print(f"Task ID: {result.id}")

# Or trigger batch collection
result = fetch_data_batch.delay()
print(f"Batch task ID: {result.id}")
```

### 3. Monitor Task Execution

#### Using Flower UI:
- Open http://localhost:5555
- View active tasks, completed tasks, and task details
- Monitor worker status and performance

#### Using Redis CLI:
```bash
redis-cli
> KEYS celery*
> GET celery-task-meta-<task-id>
```

#### Using Logs:
```bash
# Docker logs
docker-compose logs -f celery-worker

# Local logs
tail -f celery_worker.log
```

### 4. Verify Data in Elasticsearch

```bash
# Check indices
curl http://localhost:9200/_cat/indices?v

# Query social mentions
curl -X GET "http://localhost:9200/social_mentions/_search?pretty" -H 'Content-Type: application/json' -d'
{
  "query": { "match_all": {} },
  "size": 5
}'

# Query news articles
curl -X GET "http://localhost:9200/news_articles/_search?pretty" -H 'Content-Type: application/json' -d'
{
  "query": { "match_all": {} },
  "size": 5
}'
```

### 5. Check Database for Risk Entries

```sql
-- Connect to PostgreSQL
psql -U snapdev -d snapdev

-- Check risks
SELECT id, partner_id, title, severity, risk_score, detected_at 
FROM risks 
ORDER BY detected_at DESC 
LIMIT 10;

-- Check partner metrics
SELECT partner_id, metric_date, sentiment_score, mention_count, risk_count, overall_score
FROM partner_metrics
ORDER BY metric_date DESC
LIMIT 10;
```

## Task Schedule

### Periodic Tasks (Celery Beat)

1. **Data Collection** (`fetch_data_batch`)
   - Runs every 15 minutes
   - Collects data for all active keywords
   - Queues AI processing tasks

2. **Metrics Update** (`update_metrics`)
   - Runs every hour (on the hour)
   - Updates partner metrics and scores
   - Aggregates sentiment and risk data

## AI Models

### Sentiment Analysis
- **Model**: `distilbert-base-uncased-finetuned-sst-2-english`
- **Size**: ~250MB
- **Output**: POSITIVE, NEGATIVE, or NEUTRAL with confidence score

### Named Entity Recognition
- **Model**: `dslim/bert-base-NER`
- **Size**: ~400MB
- **Entities**: Organizations, Persons, Locations

### First Run Note
On first run, models will be downloaded automatically. This may take a few minutes depending on your internet connection. Models are cached in `./model_cache/` directory.

## Performance Considerations

### Resource Usage

- **Memory**: Each worker needs ~2-4GB RAM (due to ML models)
- **CPU**: Sentiment analysis is CPU-intensive
- **Storage**: Models require ~1GB disk space

### Optimization Tips

1. **Use GPU if available**:
   ```env
   USE_GPU=true
   ```

2. **Adjust worker concurrency**:
   ```bash
   celery -A worker.celery_app worker --concurrency=2  # Lower for limited resources
   ```

3. **Separate queues**:
   ```bash
   # Data collection worker (lightweight)
   celery -A worker.celery_app worker -Q data_collection --concurrency=4

   # AI processing worker (heavy)
   celery -A worker.celery_app worker -Q ai_processing --concurrency=2
   ```

4. **Model caching**: Models are loaded once per worker and reused

## Troubleshooting

### Issue: Tasks not executing

**Check:**
1. Celery worker is running: `docker-compose ps celery-worker`
2. Redis is accessible: `redis-cli ping`
3. Tasks are registered: Check worker logs for "Registered tasks"

### Issue: Out of memory

**Solutions:**
1. Reduce worker concurrency
2. Use smaller models
3. Increase Docker memory limit
4. Process fewer items per batch

### Issue: Slow AI processing

**Solutions:**
1. Enable GPU if available
2. Reduce batch sizes in config
3. Use lighter models
4. Add more workers

### Issue: Elasticsearch connection failed

**Check:**
1. Elasticsearch is running: `curl http://localhost:9200`
2. Indices are created: `curl http://localhost:9200/_cat/indices`
3. Check Elasticsearch logs: `docker-compose logs elasticsearch`

## Next Steps (Sprint 3)

Sprint 3 will implement:
- API endpoints to access collected data
- Real-time data streaming
- Advanced analytics and reporting
- Integration with real news APIs
- Enhanced risk detection algorithms

## Monitoring and Maintenance

### Daily Checks
- Monitor Flower dashboard for failed tasks
- Check Elasticsearch disk usage
- Review high-risk alerts

### Weekly Maintenance
- Clear old Celery results: `celery -A worker.celery_app purge`
- Archive old Elasticsearch data
- Review and optimize task performance

### Logs Location
- Worker logs: `celery_worker.log`
- Docker logs: `docker-compose logs`
- Application logs: Check FastAPI logs when API is running

## Support

For issues or questions:
1. Check logs first
2. Review this documentation
3. Check Celery documentation: https://docs.celeryq.dev/
4. Check Transformers documentation: https://huggingface.co/docs/transformers/