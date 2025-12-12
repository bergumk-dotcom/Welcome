"""
Celery tasks for data collection
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.celery_app import celery_app
from app.core.config import settings
from app.db.session import async_session_maker
from app.db.elasticsearch import es_client
from app.models.monitored_keyword import MonitoredKeyword
from app.models.partner import Partner
from app.services.data_source_manager import create_data_source_manager, DataSourceManager
from app.services.data_processor import data_processor
from app.services.broadcaster import broadcaster

logger = logging.getLogger(__name__)

# Global data source manager instance
_data_source_manager: Optional[DataSourceManager] = None


def get_data_source_manager() -> DataSourceManager:
    """Get or create the data source manager instance."""
    global _data_source_manager
    
    if _data_source_manager is None:
        _data_source_manager = create_data_source_manager(
            news_api_key=settings.NEWSAPI_KEY if settings.ENABLE_NEWSAPI else None,
            reddit_client_id=settings.REDDIT_CLIENT_ID if settings.ENABLE_REDDIT else None,
            reddit_client_secret=settings.REDDIT_CLIENT_SECRET if settings.ENABLE_REDDIT else None,
            reddit_user_agent=settings.REDDIT_USER_AGENT if settings.ENABLE_REDDIT else None,
            twitter_bearer_token=settings.TWITTER_BEARER_TOKEN if settings.ENABLE_TWITTER else None,
            use_mock_fallback=settings.USE_MOCK_FALLBACK,
        )
        logger.info("Data source manager initialized")
    
    return _data_source_manager


@celery_app.task(
    bind=True,
    name="app.tasks.data_collection.fetch_data_batch",
    max_retries=3,
    default_retry_delay=300  # 5 minutes
)
def fetch_data_batch(self):
    """
    Periodic task to fetch data for all active keywords
    This is the main scheduled task that runs every 15 minutes
    """
    try:
        logger.info("Starting batch data collection")
        
        # Get all active keywords from database
        import asyncio
        keywords = asyncio.run(_get_active_keywords())
        
        if not keywords:
            logger.info("No active keywords found")
            return {"status": "success", "message": "No active keywords"}
        
        logger.info(f"Found {len(keywords)} active keywords")
        
        # Process each keyword
        results = []
        for keyword_data in keywords:
            try:
                # Trigger async task for each keyword
                result = process_keyword.delay(
                    keyword_data["keyword"],
                    keyword_data["partner_id"]
                )
                results.append({
                    "keyword": keyword_data["keyword"],
                    "task_id": result.id
                })
            except Exception as e:
                logger.error(f"Error queuing task for keyword {keyword_data['keyword']}: {str(e)}")
        
        logger.info(f"Queued {len(results)} keyword processing tasks")
        return {
            "status": "success",
            "keywords_processed": len(results),
            "tasks": results
        }
        
    except Exception as e:
        logger.error(f"Error in fetch_data_batch: {str(e)}")
        # Retry the task
        raise self.retry(exc=e)


@celery_app.task(
    bind=True,
    name="app.tasks.data_collection.process_keyword",
    max_retries=3,
    default_retry_delay=60
)
def process_keyword(self, keyword: str, partner_id: int):
    """
    Process data collection for a specific keyword
    
    Args:
        keyword: Keyword to search for
        partner_id: ID of the partner this keyword belongs to
    """
    try:
        logger.info(f"Processing keyword: {keyword} for partner {partner_id}")
        
        import asyncio
        result = asyncio.run(_process_keyword_async(keyword, partner_id))
        
        logger.info(f"Completed processing keyword: {keyword}")
        return result
        
    except Exception as e:
        logger.error(f"Error processing keyword {keyword}: {str(e)}")
        raise self.retry(exc=e)


async def _get_active_keywords() -> List[Dict[str, Any]]:
    """Get all active monitored keywords from database"""
    async with async_session_maker() as session:
        try:
            # Query active keywords with their partners
            stmt = (
                select(MonitoredKeyword, Partner)
                .join(Partner, MonitoredKeyword.partner_id == Partner.id)
                .where(MonitoredKeyword.is_active == True)
                .where(Partner.is_active == True)
            )
            
            result = await session.execute(stmt)
            rows = result.all()
            
            keywords = []
            for keyword, partner in rows:
                keywords.append({
                    "keyword": keyword.keyword,
                    "partner_id": partner.id,
                    "partner_name": partner.name
                })
            
            return keywords
            
        except Exception as e:
            logger.error(f"Error fetching active keywords: {str(e)}")
            return []


async def _process_keyword_async(keyword: str, partner_id: int) -> Dict[str, Any]:
    """
    Async function to process a keyword
    
    Args:
        keyword: Keyword to search for
        partner_id: Partner ID
        
    Returns:
        Processing results
    """
    try:
        # Get data source manager
        manager = get_data_source_manager()
        
        # Set date range (last 24 hours)
        to_date = datetime.utcnow()
        from_date = to_date - timedelta(hours=24)
        
        # Fetch data from all sources using the manager
        logger.info(f"Fetching data for keyword: {keyword}")
        
        try:
            # Fetch news articles
            logger.info(f"Fetching news articles for: {keyword}")
            news_results = await manager.fetch_news(
                keywords=[keyword],
                limit=settings.MAX_ARTICLES_PER_KEYWORD,
                from_date=from_date,
                to_date=to_date,
            )
            
            # Fetch social media mentions
            logger.info(f"Fetching social mentions for: {keyword}")
            social_results = await manager.fetch_social_media(
                keywords=[keyword],
                limit=settings.MAX_MENTIONS_PER_KEYWORD,
                platforms=["reddit", "twitter"],
            )
            
            # Convert to old format for compatibility with existing processing
            articles = _convert_to_article_format(news_results)
            mentions = _convert_to_mention_format(social_results)
            
            logger.info(
                f"Data fetched for {keyword}: {len(articles)} articles, {len(mentions)} mentions"
            )
            
        except Exception as e:
            logger.error(f"Error fetching data for {keyword}: {str(e)}")
            # If fetching fails, use empty lists
            articles = []
            mentions = []
        
        # Process articles
        processed_articles = data_processor.process_articles(articles)
        
        # Process mentions
        processed_mentions = data_processor.process_mentions(mentions)
        
        # Connect to Elasticsearch
        await es_client.connect()
        
        # Prepare for Elasticsearch
        es_articles = [
            data_processor.prepare_for_elasticsearch(article, "article")
            for article in processed_articles
        ]
        
        es_mentions = [
            data_processor.prepare_for_elasticsearch(mention, "mention")
            for mention in processed_mentions
        ]
        
        # Index in Elasticsearch
        articles_result = {"success": 0, "failed": 0}
        if es_articles:
            articles_result = await es_client.bulk_index("articles", es_articles)
        
        mentions_result = {"success": 0, "failed": 0}
        if es_mentions:
            mentions_result = await es_client.bulk_index("mentions", es_mentions)
        
        # Close Elasticsearch connection
        await es_client.close()
        
        # Trigger AI processing for the collected data
        from app.tasks.ai_processing import analyze_content
        
        # Queue AI processing tasks
        ai_tasks = []
        for article in processed_articles[:10]:  # Process top 10 articles
            task = analyze_content.delay(
                content=article["content"],
                content_type="article",
                keyword=keyword,
                partner_id=partner_id,
                metadata={"title": article["title"], "source": article["source"]}
            )
            ai_tasks.append(task.id)
        
        for mention in processed_mentions[:20]:  # Process top 20 mentions
            task = analyze_content.delay(
                content=mention["text"],
                content_type="mention",
                keyword=keyword,
                partner_id=partner_id,
                metadata={"platform": mention["platform"], "username": mention["username"]}
            )
            ai_tasks.append(task.id)
        
        result = {
            "keyword": keyword,
            "partner_id": partner_id,
            "articles_collected": len(articles),
            "articles_processed": len(processed_articles),
            "articles_indexed": articles_result["success"],
            "mentions_collected": len(mentions),
            "mentions_processed": len(processed_mentions),
            "mentions_indexed": mentions_result["success"],
            "ai_tasks_queued": len(ai_tasks),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Broadcast new mentions if any were indexed
        if mentions_result["success"] > 0:
            try:
                broadcaster.broadcast_new_mention({
                    "keyword": keyword,
                    "partner_id": partner_id,
                    "count": mentions_result["success"],
                    "total_collected": len(mentions)
                })
            except Exception as e:
                logger.error(f"Failed to broadcast new mentions: {e}")
        
        logger.info(f"Keyword processing complete: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in _process_keyword_async: {str(e)}")
        raise


def _convert_to_article_format(normalized_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Convert normalized data format to legacy article format for compatibility.
    
    Args:
        normalized_data: List of normalized data items
        
    Returns:
        List of articles in legacy format
    """
    articles = []
    
    for item in normalized_data:
        # Convert to legacy format
        article = {
            "source": {
                "id": None,
                "name": item["metadata"].get("source_name", "Unknown")
            },
            "author": item["author"],
            "title": item["title"],
            "description": item["content"][:200] if len(item["content"]) > 200 else item["content"],
            "url": item["url"],
            "urlToImage": item["metadata"].get("image_url"),
            "publishedAt": item["published_at"].isoformat(),
            "content": item["content"],
            "keyword": item["keywords"][0] if item["keywords"] else ""
        }
        articles.append(article)
    
    return articles


def _convert_to_mention_format(normalized_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Convert normalized data format to legacy mention format for compatibility.
    
    Args:
        normalized_data: List of normalized data items
        
    Returns:
        List of mentions in legacy format
    """
    mentions = []
    
    for item in normalized_data:
        # Determine platform from source
        platform = item["source"]
        if platform == "news":
            platform = "twitter"  # Default news to twitter for compatibility
        
        # Convert to legacy format
        mention = {
            "id": item["id"],
            "platform": platform,
            "username": item["author"].replace("@", ""),
            "text": item["content"],
            "created_at": item["published_at"].isoformat(),
            "keyword": item["keywords"][0] if item["keywords"] else "",
            "url": item["url"],
            "engagement": item["metadata"].get("engagement", {}),
            "verified": item["metadata"].get("verified", False),
            "follower_count": item["metadata"].get("follower_count", 0),
        }
        mentions.append(mention)
    
    return mentions


@celery_app.task(
    bind=True,
    name="app.tasks.data_collection.collect_partner_data",
    max_retries=2
)
def collect_partner_data(self, partner_id: int):
    """
    Collect data for all keywords of a specific partner
    
    Args:
        partner_id: ID of the partner
    """
    try:
        logger.info(f"Collecting data for partner: {partner_id}")
        
        import asyncio
        result = asyncio.run(_collect_partner_data_async(partner_id))
        
        return result
        
    except Exception as e:
        logger.error(f"Error collecting partner data: {str(e)}")
        raise self.retry(exc=e)


async def _collect_partner_data_async(partner_id: int) -> Dict[str, Any]:
    """Async function to collect data for a partner"""
    async with async_session_maker() as session:
        try:
            # Get partner's keywords
            stmt = (
                select(MonitoredKeyword)
                .where(MonitoredKeyword.partner_id == partner_id)
                .where(MonitoredKeyword.is_active == True)
            )
            
            result = await session.execute(stmt)
            keywords = result.scalars().all()
            
            if not keywords:
                return {
                    "partner_id": partner_id,
                    "keywords_processed": 0,
                    "message": "No active keywords found"
                }
            
            # Process each keyword
            tasks = []
            for keyword in keywords:
                task = process_keyword.delay(keyword.keyword, partner_id)
                tasks.append(task.id)
            
            return {
                "partner_id": partner_id,
                "keywords_processed": len(keywords),
                "tasks_queued": len(tasks),
                "task_ids": tasks
            }
            
        except Exception as e:
            logger.error(f"Error in _collect_partner_data_async: {str(e)}")
            raise