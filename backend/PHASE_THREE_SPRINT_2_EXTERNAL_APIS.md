# Phase Three Sprint 2: External API Integrations

This document provides comprehensive setup and usage instructions for the external API integrations implemented in Sprint 2.

## Overview

Sprint 2 implements real external API integrations for data collection from:
- **NewsAPI** - News articles from various sources
- **Reddit** - Posts and comments from subreddits
- **Twitter/X** - Tweets and user content

The implementation uses an adapter pattern with automatic fallback to mock data when APIs are unavailable or rate-limited.

## Architecture

### Components

1. **Base Adapter** (`app/services/adapters/base.py`)
   - Abstract base class defining the adapter interface
   - Common error handling and rate limiting
   - Metrics tracking and logging

2. **Specific Adapters**
   - `NewsAPIAdapter` - NewsAPI.org integration
   - `RedditAdapter` - Reddit API via asyncpraw
   - `TwitterAdapter` - Twitter API v2 via tweepy

3. **Data Source Manager** (`app/services/data_source_manager.py`)
   - Manages multiple adapters
   - Routes requests to appropriate sources
   - Handles fallback to mock data
   - Aggregates results from multiple sources

4. **Rate Limiter** (`app/core/rate_limiter.py`)
   - Token bucket algorithm
   - Redis-based for distributed systems
   - Per-source rate limit tracking
   - Automatic quota reset

5. **API Endpoints** (`app/api/v1/endpoints/data_sources.py`)
   - Status monitoring
   - Usage statistics
   - Connection testing
   - Rate limit management

## Getting API Keys

### NewsAPI

1. Visit [https://newsapi.org/](https://newsapi.org/)
2. Click "Get API Key" and sign up for a free account
3. Copy your API key from the dashboard

**Free Tier Limits:**
- 100 requests per day
- 100 results per request
- Last 30 days of articles

### Reddit API

1. Visit [https://www.reddit.com/prefs/apps](https://www.reddit.com/prefs/apps)
2. Click "Create App" or "Create Another App"
3. Fill in the form:
   - **Name**: Your app name (e.g., "SnapDev Data Collector")
   - **App type**: Select "script"
   - **Description**: Brief description
   - **About URL**: Leave blank or use your website
   - **Redirect URI**: Use `http://localhost:8080`
4. Click "Create app"
5. Copy the **client ID** (under the app name) and **client secret**

**Rate Limits:**
- 60 requests per minute per OAuth client
- 600 requests per 10 minutes

### Twitter API v2

1. Visit [https://developer.twitter.com/](https://developer.twitter.com/)
2. Sign up for a developer account (if you haven't already)
3. Create a new project and app
4. Navigate to your app's "Keys and tokens" section
5. Generate a **Bearer Token**

**Essential Tier Limits:**
- 500,000 tweets read per month
- 450 requests per 15 minutes (app rate limit)
- Last 7 days of tweets (search)

## Configuration

### Environment Variables

Add the following to your `.env` file:

```bash
# NewsAPI Configuration
NEWSAPI_KEY=your_newsapi_key_here
ENABLE_NEWSAPI=True

# Reddit API Configuration
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=SnapDev:v1.0.0 (by /u/your_reddit_username)
ENABLE_REDDIT=True

# Twitter API Configuration
TWITTER_BEARER_TOKEN=your_twitter_bearer_token
ENABLE_TWITTER=True

# Data Source Settings
USE_MOCK_FALLBACK=True  # Fallback to mock data if APIs fail
NEWSAPI_DAILY_LIMIT=100
REDDIT_REQUESTS_PER_MINUTE=60
TWITTER_REQUESTS_PER_15MIN=450
```

### Enabling/Disabling Sources

You can enable or disable individual data sources by setting the corresponding environment variables:

- `ENABLE_NEWSAPI=True/False`
- `ENABLE_REDDIT=True/False`
- `ENABLE_TWITTER=True/False`

When a source is disabled, the system will use mock data for that source (if `USE_MOCK_FALLBACK=True`).

## Installation

1. **Install Dependencies**

```bash
cd backend
pip install -r requirements.txt
```

New dependencies added:
- `newsapi-python` - NewsAPI client
- `asyncpraw` - Async Reddit API client
- `tweepy` - Twitter API client
- `aiohttp` - Async HTTP client
- `python-dotenv` - Environment variable management

2. **Configure Environment**

Copy `.env.example` to `.env` and add your API keys:

```bash
cp .env.example .env
# Edit .env and add your API keys
```

3. **Start Services**

Ensure Redis is running (required for rate limiting):

```bash
# Using Docker
docker-compose up -d redis

# Or using local Redis
redis-server
```

4. **Start the Application**

```bash
# Start FastAPI server
uvicorn app.main:app --reload

# Start Celery worker (in another terminal)
celery -A app.core.celery_app worker --loglevel=info
```

## Usage

### Automatic Data Collection

The system automatically collects data every 15 minutes via Celery tasks. The data collection tasks now use the DataSourceManager to fetch from real APIs with automatic fallback to mock data.

### Manual Testing

#### Test Individual Sources

Use the admin API endpoints to test connections:

```bash
# Test NewsAPI
curl -X POST "http://localhost:8000/api/v1/data-sources/news/test" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Test Reddit
curl -X POST "http://localhost:8000/api/v1/data-sources/reddit/test" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Test Twitter
curl -X POST "http://localhost:8000/api/v1/data-sources/twitter/test" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Test all sources
curl -X POST "http://localhost:8000/api/v1/data-sources/test-all" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

#### Check Status

```bash
# Get status of all data sources
curl "http://localhost:8000/api/v1/data-sources/status" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get usage statistics
curl "http://localhost:8000/api/v1/data-sources/usage" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get rate limit information
curl "http://localhost:8000/api/v1/data-sources/rate-limits" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Programmatic Usage

```python
from app.services.data_source_manager import create_data_source_manager
from app.core.config import settings

# Create manager
manager = create_data_source_manager(
    news_api_key=settings.NEWSAPI_KEY,
    reddit_client_id=settings.REDDIT_CLIENT_ID,
    reddit_client_secret=settings.REDDIT_CLIENT_SECRET,
    reddit_user_agent=settings.REDDIT_USER_AGENT,
    twitter_bearer_token=settings.TWITTER_BEARER_TOKEN,
    use_mock_fallback=True,
)

# Fetch news articles
news = await manager.fetch_news(
    keywords=["AI", "machine learning"],
    limit=10
)

# Fetch social media mentions
social = await manager.fetch_social_media(
    keywords=["OpenAI", "ChatGPT"],
    limit=50,
    platforms=["reddit", "twitter"]
)

# Fetch from all sources
all_data = await manager.fetch_all(
    keywords=["artificial intelligence"],
    news_limit=10,
    social_limit=50
)
```

## Rate Limiting

### How It Works

The rate limiter uses a token bucket algorithm:
- Each source has a bucket with a maximum capacity
- Tokens are consumed when making requests
- Tokens are refilled at a configured rate
- Requests are blocked when the bucket is empty

### Configuration

Rate limits are configured per source in `app/core/rate_limiter.py`:

```python
source_configs = {
    "news": {
        "capacity": 100,        # 100 requests
        "refill_rate": 100,     # 100 tokens
        "refill_period": 86400, # per 24 hours
    },
    "reddit": {
        "capacity": 60,         # 60 requests
        "refill_rate": 60,      # 60 tokens
        "refill_period": 60,    # per minute
    },
    "twitter": {
        "capacity": 450,        # 450 requests
        "refill_rate": 450,     # 450 tokens
        "refill_period": 900,   # per 15 minutes
    },
}
```

### Monitoring

Check rate limit status via API:

```bash
curl "http://localhost:8000/api/v1/data-sources/rate-limits" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response:
```json
{
  "rate_limits": {
    "news": {
      "tokens_available": 95.5,
      "capacity": 100,
      "usage_percentage": 4.5
    },
    "reddit": {
      "tokens_available": 58.2,
      "capacity": 60,
      "usage_percentage": 3.0
    }
  }
}
```

### Resetting Rate Limits

Admin users can reset rate limits:

```bash
curl -X POST "http://localhost:8000/api/v1/data-sources/rate-limits/news/reset" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Fallback Behavior

When `USE_MOCK_FALLBACK=True`, the system automatically falls back to mock data when:

1. **API is disabled** - Source is not enabled in configuration
2. **Rate limit exceeded** - API quota has been exhausted
3. **Authentication fails** - Invalid or expired API keys
4. **API error** - Network issues or API downtime

The fallback is transparent to the rest of the application, ensuring continuous operation.

## Monitoring and Troubleshooting

### Check Logs

```bash
# Application logs
tail -f logs/app.log

# Celery worker logs
tail -f logs/celery.log
```

### Common Issues

#### 1. "Rate limit exceeded"

**Cause**: API quota exhausted
**Solution**: 
- Wait for quota to reset
- Reduce `DATA_COLLECTION_INTERVAL_MINUTES`
- Enable `USE_MOCK_FALLBACK=True`

#### 2. "Authentication failed"

**Cause**: Invalid or missing API keys
**Solution**:
- Verify API keys in `.env`
- Check if keys are expired
- Regenerate keys if necessary

#### 3. "Connection timeout"

**Cause**: Network issues or API downtime
**Solution**:
- Check internet connection
- Verify API status pages
- Enable `USE_MOCK_FALLBACK=True`

#### 4. "Redis connection failed"

**Cause**: Redis not running
**Solution**:
```bash
# Start Redis
docker-compose up -d redis
# Or
redis-server
```

### Health Checks

```bash
# Check all data sources
curl "http://localhost:8000/api/v1/data-sources/status"

# Test connections
curl -X POST "http://localhost:8000/api/v1/data-sources/test-all"
```

## API Endpoints

All endpoints require admin authentication.

### GET `/api/v1/data-sources/status`
Get status of all data sources including metrics and configuration.

### GET `/api/v1/data-sources/usage`
Get API usage statistics for all sources.

### POST `/api/v1/data-sources/{source}/test`
Test connection to a specific data source (news, reddit, twitter).

### POST `/api/v1/data-sources/test-all`
Test connections to all configured data sources.

### GET `/api/v1/data-sources/rate-limits`
Get rate limit information for all sources.

### POST `/api/v1/data-sources/rate-limits/{source}/reset`
Reset rate limit for a specific source.

### GET `/api/v1/data-sources/config`
Get data source configuration (without sensitive keys).

## Best Practices

1. **Start with Mock Data**
   - Set `USE_MOCK_FALLBACK=True` initially
   - Test the system with mock data
   - Gradually enable real APIs

2. **Monitor Rate Limits**
   - Check usage regularly
   - Set up alerts for high usage
   - Adjust collection intervals as needed

3. **Secure API Keys**
   - Never commit `.env` to version control
   - Use environment-specific keys
   - Rotate keys periodically

4. **Handle Errors Gracefully**
   - Enable fallback to mock data
   - Log all API errors
   - Monitor error rates

5. **Optimize API Usage**
   - Cache results when possible
   - Batch requests when supported
   - Use appropriate collection intervals

## Performance Considerations

- **Caching**: Results are cached for 1 hour by default
- **Async Operations**: All API calls are asynchronous
- **Rate Limiting**: Distributed rate limiting via Redis
- **Fallback**: Automatic fallback prevents service disruption

## Security

- API keys are stored in environment variables
- Keys are never logged or exposed in responses
- Admin-only endpoints for sensitive operations
- Rate limiting prevents abuse

## Next Steps

After setting up external APIs:

1. **Monitor Usage**: Check the admin dashboard regularly
2. **Adjust Limits**: Tune rate limits based on actual usage
3. **Scale Up**: Consider paid API tiers for higher limits
4. **Add Sources**: Extend with additional data sources as needed

## Support

For issues or questions:
- Check logs for error details
- Review API provider documentation
- Test connections via admin endpoints
- Enable mock fallback for debugging

## References

- [NewsAPI Documentation](https://newsapi.org/docs)
- [Reddit API Documentation](https://www.reddit.com/dev/api)
- [Twitter API v2 Documentation](https://developer.twitter.com/en/docs/twitter-api)
- [asyncpraw Documentation](https://asyncpraw.readthedocs.io/)
- [tweepy Documentation](https://docs.tweepy.org/)