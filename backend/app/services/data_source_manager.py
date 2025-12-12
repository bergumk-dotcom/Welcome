"""
Data Source Manager for coordinating multiple data source adapters.
Manages routing, fallback, and aggregation of data from various sources.
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
from enum import Enum

from .adapters.base import (
    BaseAdapter,
    DataSourceType,
    DataSourceError,
    RateLimitError,
    AuthenticationError,
)
from .adapters.newsapi import NewsAPIAdapter
from .adapters.reddit import RedditAdapter
from .adapters.twitter import TwitterAdapter
from .news_api import news_api_service
from .social_media import social_media_service

logger = logging.getLogger(__name__)


class DataSourceManager:
    """
    Manages multiple data source adapters and provides unified interface.
    
    Features:
    - Route requests to appropriate adapters
    - Fallback to mock data if real APIs fail
    - Aggregate data from multiple sources
    - Track usage and quotas
    - Handle errors gracefully
    """
    
    def __init__(
        self,
        news_adapter: Optional[NewsAPIAdapter] = None,
        reddit_adapter: Optional[RedditAdapter] = None,
        twitter_adapter: Optional[TwitterAdapter] = None,
        use_mock_fallback: bool = True,
    ):
        """
        Initialize the data source manager.
        
        Args:
            news_adapter: NewsAPI adapter instance
            reddit_adapter: Reddit adapter instance
            twitter_adapter: Twitter adapter instance
            use_mock_fallback: Whether to fallback to mock data on failure
        """
        self.adapters: Dict[DataSourceType, BaseAdapter] = {}
        self.use_mock_fallback = use_mock_fallback
        
        # Register adapters
        if news_adapter:
            self.adapters[DataSourceType.NEWS] = news_adapter
        if reddit_adapter:
            self.adapters[DataSourceType.REDDIT] = reddit_adapter
        if twitter_adapter:
            self.adapters[DataSourceType.TWITTER] = twitter_adapter
        
        logger.info(
            f"DataSourceManager initialized with {len(self.adapters)} adapters",
            extra={
                "adapters": list(self.adapters.keys()),
                "mock_fallback": use_mock_fallback,
            }
        )
    
    async def fetch_news(
        self,
        keywords: List[str],
        limit: int = 10,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch news articles from NewsAPI or fallback to mock data.
        
        Args:
            keywords: List of keywords to search for
            limit: Maximum number of results
            **kwargs: Additional parameters for the adapter
            
        Returns:
            List of normalized news articles
        """
        adapter = self.adapters.get(DataSourceType.NEWS)
        
        # Try real API first
        if adapter and adapter.enabled:
            try:
                logger.info(f"Fetching news from NewsAPI for keywords: {keywords}")
                results = await adapter.fetch_and_normalize(
                    keywords=keywords,
                    limit=limit,
                    **kwargs
                )
                
                # Add keywords to results
                for item in results:
                    item["keywords"] = keywords
                
                return results
                
            except RateLimitError as e:
                logger.warning(f"NewsAPI rate limit hit: {str(e)}")
                if not self.use_mock_fallback:
                    raise
                    
            except AuthenticationError as e:
                logger.error(f"NewsAPI authentication failed: {str(e)}")
                if not self.use_mock_fallback:
                    raise
                    
            except DataSourceError as e:
                logger.error(f"NewsAPI error: {str(e)}")
                if not self.use_mock_fallback:
                    raise
        
        # Fallback to mock data
        if self.use_mock_fallback:
            logger.info(f"Using mock news data for keywords: {keywords}")
            return await self._fetch_mock_news(keywords, limit)
        
        return []
    
    async def fetch_social_media(
        self,
        keywords: List[str],
        limit: int = 50,
        platforms: Optional[List[str]] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch social media mentions from Reddit/Twitter or fallback to mock data.
        
        Args:
            keywords: List of keywords to search for
            limit: Maximum number of results
            platforms: List of platforms to search (reddit, twitter)
            **kwargs: Additional parameters for adapters
            
        Returns:
            List of normalized social media mentions
        """
        results = []
        
        # Determine which platforms to use
        if not platforms:
            platforms = ["reddit", "twitter"]
        
        # Fetch from Reddit
        if "reddit" in platforms:
            reddit_results = await self._fetch_from_reddit(keywords, limit // 2, **kwargs)
            results.extend(reddit_results)
        
        # Fetch from Twitter
        if "twitter" in platforms:
            twitter_results = await self._fetch_from_twitter(keywords, limit // 2, **kwargs)
            results.extend(twitter_results)
        
        # If no results from real APIs and fallback is enabled, use mock data
        if not results and self.use_mock_fallback:
            logger.info(f"Using mock social media data for keywords: {keywords}")
            results = await self._fetch_mock_social_media(keywords, limit, platforms)
        
        return results[:limit]
    
    async def _fetch_from_reddit(
        self,
        keywords: List[str],
        limit: int,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Fetch from Reddit adapter with error handling."""
        adapter = self.adapters.get(DataSourceType.REDDIT)
        
        if not adapter or not adapter.enabled:
            return []
        
        try:
            logger.info(f"Fetching from Reddit for keywords: {keywords}")
            results = await adapter.fetch_and_normalize(
                keywords=keywords,
                limit=limit,
                **kwargs
            )
            
            # Add keywords to results
            for item in results:
                item["keywords"] = keywords
            
            return results
            
        except RateLimitError as e:
            logger.warning(f"Reddit rate limit hit: {str(e)}")
            return []
            
        except AuthenticationError as e:
            logger.error(f"Reddit authentication failed: {str(e)}")
            return []
            
        except DataSourceError as e:
            logger.error(f"Reddit error: {str(e)}")
            return []
    
    async def _fetch_from_twitter(
        self,
        keywords: List[str],
        limit: int,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Fetch from Twitter adapter with error handling."""
        adapter = self.adapters.get(DataSourceType.TWITTER)
        
        if not adapter or not adapter.enabled:
            return []
        
        try:
            logger.info(f"Fetching from Twitter for keywords: {keywords}")
            results = await adapter.fetch_and_normalize(
                keywords=keywords,
                limit=limit,
                **kwargs
            )
            
            # Add keywords to results
            for item in results:
                item["keywords"] = keywords
            
            return results
            
        except RateLimitError as e:
            logger.warning(f"Twitter rate limit hit: {str(e)}")
            return []
            
        except AuthenticationError as e:
            logger.error(f"Twitter authentication failed: {str(e)}")
            return []
            
        except DataSourceError as e:
            logger.error(f"Twitter error: {str(e)}")
            return []
    
    async def _fetch_mock_news(
        self,
        keywords: List[str],
        limit: int
    ) -> List[Dict[str, Any]]:
        """Fetch mock news data."""
        try:
            articles = await news_api_service.fetch_articles(
                keywords=keywords,
                max_results=limit
            )
            
            # Normalize mock data to standard format
            normalized = []
            for article in articles:
                normalized.append({
                    "id": f"mock_news_{hash(article['url'])}",
                    "source": "news",
                    "title": article["title"],
                    "content": article["description"],
                    "url": article["url"],
                    "author": article["author"],
                    "published_at": datetime.fromisoformat(
                        article["publishedAt"].replace("Z", "+00:00")
                    ),
                    "metadata": {
                        "source_name": article["source"]["name"],
                        "image_url": article.get("urlToImage"),
                        "full_content": article.get("content"),
                        "mock": True,
                    },
                    "keywords": keywords,
                })
            
            return normalized
            
        except Exception as e:
            logger.error(f"Error fetching mock news: {str(e)}")
            return []
    
    async def _fetch_mock_social_media(
        self,
        keywords: List[str],
        limit: int,
        platforms: List[str]
    ) -> List[Dict[str, Any]]:
        """Fetch mock social media data."""
        try:
            mentions = await social_media_service.fetch_mentions(
                keywords=keywords,
                max_results=limit,
                platforms=platforms
            )
            
            # Normalize mock data to standard format
            normalized = []
            for mention in mentions:
                normalized.append({
                    "id": f"mock_{mention['platform']}_{mention['id']}",
                    "source": mention["platform"],
                    "title": f"Post by @{mention['username']}",
                    "content": mention["text"],
                    "url": mention["url"],
                    "author": f"@{mention['username']}",
                    "published_at": datetime.fromisoformat(
                        mention["created_at"].replace("Z", "+00:00")
                    ),
                    "metadata": {
                        "platform": mention["platform"],
                        "verified": mention["verified"],
                        "follower_count": mention["follower_count"],
                        "engagement": mention["engagement"],
                        "mock": True,
                    },
                    "keywords": keywords,
                })
            
            return normalized
            
        except Exception as e:
            logger.error(f"Error fetching mock social media: {str(e)}")
            return []
    
    async def fetch_all(
        self,
        keywords: List[str],
        news_limit: int = 10,
        social_limit: int = 50,
        **kwargs
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Fetch data from all available sources.
        
        Args:
            keywords: List of keywords to search for
            news_limit: Maximum news articles to fetch
            social_limit: Maximum social media mentions to fetch
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with 'news' and 'social' keys containing results
        """
        logger.info(f"Fetching all data for keywords: {keywords}")
        
        # Fetch news and social media in parallel would be ideal,
        # but for simplicity we'll do them sequentially
        news_results = await self.fetch_news(keywords, news_limit, **kwargs)
        social_results = await self.fetch_social_media(keywords, social_limit, **kwargs)
        
        return {
            "news": news_results,
            "social": social_results,
        }
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get status of all data sources.
        
        Returns:
            Dictionary with status information for each source
        """
        status = {
            "sources": {},
            "mock_fallback_enabled": self.use_mock_fallback,
        }
        
        for source_type, adapter in self.adapters.items():
            status["sources"][source_type] = {
                "enabled": adapter.enabled,
                "metrics": adapter.get_metrics(),
            }
        
        return status
    
    def get_usage(self) -> Dict[str, Any]:
        """
        Get API usage statistics for all sources.
        
        Returns:
            Dictionary with usage information
        """
        usage = {}
        
        for source_type, adapter in self.adapters.items():
            metrics = adapter.get_metrics()
            usage[source_type] = {
                "total_requests": metrics["total_requests"],
                "successful_requests": metrics["successful_requests"],
                "failed_requests": metrics["failed_requests"],
                "rate_limit_hits": metrics["rate_limit_hits"],
                "last_request_time": metrics["last_request_time"],
            }
        
        return usage
    
    async def test_connections(self) -> Dict[str, Any]:
        """
        Test connections to all data sources.
        
        Returns:
            Dictionary with test results for each source
        """
        results = {}
        
        for source_type, adapter in self.adapters.items():
            try:
                result = await adapter.test_connection()
                results[source_type] = result
            except Exception as e:
                results[source_type] = {
                    "status": "error",
                    "source": source_type,
                    "message": str(e),
                }
        
        return results
    
    async def close(self):
        """Close all adapter connections."""
        for adapter in self.adapters.values():
            if hasattr(adapter, "close"):
                try:
                    await adapter.close()
                except Exception as e:
                    logger.error(f"Error closing adapter: {str(e)}")
        
        logger.info("All adapters closed")


# Factory function to create manager from config
def create_data_source_manager(
    news_api_key: Optional[str] = None,
    reddit_client_id: Optional[str] = None,
    reddit_client_secret: Optional[str] = None,
    reddit_user_agent: Optional[str] = None,
    twitter_bearer_token: Optional[str] = None,
    use_mock_fallback: bool = True,
    **kwargs
) -> DataSourceManager:
    """
    Create a DataSourceManager with configured adapters.
    
    Args:
        news_api_key: NewsAPI API key
        reddit_client_id: Reddit client ID
        reddit_client_secret: Reddit client secret
        reddit_user_agent: Reddit user agent
        twitter_bearer_token: Twitter bearer token
        use_mock_fallback: Whether to use mock data as fallback
        **kwargs: Additional configuration
        
    Returns:
        Configured DataSourceManager instance
    """
    # Create adapters
    news_adapter = None
    if news_api_key:
        try:
            news_adapter = NewsAPIAdapter(
                api_key=news_api_key,
                enabled=True,
            )
        except Exception as e:
            logger.error(f"Failed to create NewsAPI adapter: {str(e)}")
    
    reddit_adapter = None
    if all([reddit_client_id, reddit_client_secret, reddit_user_agent]):
        try:
            reddit_adapter = RedditAdapter(
                client_id=reddit_client_id,
                client_secret=reddit_client_secret,
                user_agent=reddit_user_agent,
                enabled=True,
            )
        except Exception as e:
            logger.error(f"Failed to create Reddit adapter: {str(e)}")
    
    twitter_adapter = None
    if twitter_bearer_token:
        try:
            twitter_adapter = TwitterAdapter(
                bearer_token=twitter_bearer_token,
                enabled=True,
            )
        except Exception as e:
            logger.error(f"Failed to create Twitter adapter: {str(e)}")
    
    # Create manager
    return DataSourceManager(
        news_adapter=news_adapter,
        reddit_adapter=reddit_adapter,
        twitter_adapter=twitter_adapter,
        use_mock_fallback=use_mock_fallback,
    )