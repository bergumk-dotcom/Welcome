"""
NewsAPI adapter for fetching news articles.
Free tier: 100 requests/day, 100 results per request
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging
from newsapi import NewsApiClient
from newsapi.newsapi_exception import NewsAPIException

from .base import (
    BaseAdapter,
    DataSourceType,
    DataSourceError,
    RateLimitError,
    AuthenticationError,
)

logger = logging.getLogger(__name__)


class NewsAPIAdapter(BaseAdapter):
    """
    Adapter for NewsAPI.org integration.
    
    Features:
    - Search news articles by keywords
    - Filter by date range, language, sources
    - Normalize to standard format
    - Handle rate limits (100 requests/day)
    """
    
    def __init__(
        self,
        api_key: str,
        enabled: bool = True,
        cache_ttl: int = 3600,
        language: str = "en",
        sort_by: str = "publishedAt",
        **kwargs
    ):
        """
        Initialize NewsAPI adapter.
        
        Args:
            api_key: NewsAPI API key
            enabled: Whether the adapter is enabled
            cache_ttl: Cache time-to-live in seconds
            language: Language code (default: en)
            sort_by: Sort order (relevancy, popularity, publishedAt)
            **kwargs: Additional configuration
        """
        super().__init__(
            source_type=DataSourceType.NEWS,
            enabled=enabled,
            cache_ttl=cache_ttl,
            **kwargs
        )
        
        if not api_key:
            raise ValueError("NewsAPI API key is required")
        
        self.api_key = api_key
        self.language = language
        self.sort_by = sort_by
        self.client = None
        
        # Initialize client if enabled
        if self.enabled:
            try:
                self.client = NewsApiClient(api_key=api_key)
                logger.info("NewsAPI adapter initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize NewsAPI client: {str(e)}")
                raise DataSourceError(f"NewsAPI initialization failed: {str(e)}")
    
    async def fetch(
        self,
        keywords: List[str],
        limit: int = 10,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        sources: Optional[List[str]] = None,
        domains: Optional[List[str]] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch news articles from NewsAPI.
        
        Args:
            keywords: List of keywords to search for
            limit: Maximum number of results (max 100 per request)
            from_date: Start date for articles
            to_date: End date for articles
            sources: List of news sources to search
            domains: List of domains to search
            **kwargs: Additional NewsAPI parameters
            
        Returns:
            List of raw article data from NewsAPI
            
        Raises:
            DataSourceError: If fetching fails
            RateLimitError: If rate limit is exceeded
            AuthenticationError: If API key is invalid
        """
        if not self.client:
            raise DataSourceError("NewsAPI client not initialized")
        
        # Build query string from keywords
        query = " OR ".join(keywords) if keywords else None
        if not query:
            raise ValueError("At least one keyword is required")
        
        # Set default date range (last 30 days)
        if not from_date:
            from_date = datetime.utcnow() - timedelta(days=30)
        if not to_date:
            to_date = datetime.utcnow()
        
        # Limit to max 100 results per NewsAPI constraint
        page_size = min(limit, 100)
        
        try:
            logger.info(
                f"Fetching news articles from NewsAPI",
                extra={
                    "query": query,
                    "limit": page_size,
                    "from_date": from_date.isoformat(),
                    "to_date": to_date.isoformat(),
                }
            )
            
            # Call NewsAPI
            response = self.client.get_everything(
                q=query,
                language=self.language,
                sort_by=self.sort_by,
                page_size=page_size,
                from_param=from_date.strftime("%Y-%m-%d"),
                to=to_date.strftime("%Y-%m-%d"),
                sources=",".join(sources) if sources else None,
                domains=",".join(domains) if domains else None,
            )
            
            # Check response status
            if response.get("status") != "ok":
                error_code = response.get("code", "unknown")
                error_message = response.get("message", "Unknown error")
                
                if error_code == "rateLimited":
                    raise RateLimitError(f"NewsAPI rate limit exceeded: {error_message}")
                elif error_code in ["apiKeyInvalid", "apiKeyDisabled", "apiKeyMissing"]:
                    raise AuthenticationError(f"NewsAPI authentication failed: {error_message}")
                else:
                    raise DataSourceError(f"NewsAPI error ({error_code}): {error_message}")
            
            articles = response.get("articles", [])
            
            logger.info(
                f"Successfully fetched {len(articles)} articles from NewsAPI",
                extra={"query": query, "total_results": response.get("totalResults", 0)}
            )
            
            return articles
            
        except NewsAPIException as e:
            error_message = str(e)
            
            # Check for specific error types
            if "rate limit" in error_message.lower():
                raise RateLimitError(f"NewsAPI rate limit exceeded: {error_message}")
            elif "api key" in error_message.lower():
                raise AuthenticationError(f"NewsAPI authentication failed: {error_message}")
            else:
                raise DataSourceError(f"NewsAPI error: {error_message}")
                
        except Exception as e:
            logger.error(f"Unexpected error fetching from NewsAPI: {str(e)}")
            raise DataSourceError(f"Failed to fetch from NewsAPI: {str(e)}")
    
    def normalize(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalize NewsAPI articles to standard format.
        
        Args:
            raw_data: Raw articles from NewsAPI
            
        Returns:
            List of normalized articles
        """
        normalized = []
        
        for article in raw_data:
            try:
                # Parse published date
                published_at = article.get("publishedAt")
                if isinstance(published_at, str):
                    # NewsAPI returns ISO 8601 format
                    published_at = datetime.fromisoformat(
                        published_at.replace("Z", "+00:00")
                    )
                elif not isinstance(published_at, datetime):
                    published_at = datetime.utcnow()
                
                # Extract source name
                source = article.get("source", {})
                source_name = source.get("name", "Unknown")
                
                # Build normalized item
                normalized_item = {
                    "id": f"news_{hash(article.get('url', ''))}",
                    "source": "news",
                    "title": article.get("title", ""),
                    "content": article.get("description", "") or article.get("content", ""),
                    "url": article.get("url", ""),
                    "author": article.get("author", "Unknown"),
                    "published_at": published_at,
                    "metadata": {
                        "source_name": source_name,
                        "source_id": source.get("id"),
                        "image_url": article.get("urlToImage"),
                        "full_content": article.get("content"),
                    },
                    "keywords": [],  # Will be populated by caller
                }
                
                normalized.append(normalized_item)
                
            except Exception as e:
                logger.warning(
                    f"Failed to normalize article: {str(e)}",
                    extra={"article": article}
                )
                continue
        
        return normalized
    
    def get_sources(self) -> List[Dict[str, Any]]:
        """
        Get list of available news sources from NewsAPI.
        
        Returns:
            List of news sources
        """
        if not self.client:
            return []
        
        try:
            response = self.client.get_sources(language=self.language)
            
            if response.get("status") == "ok":
                return response.get("sources", [])
            
            return []
            
        except Exception as e:
            logger.error(f"Failed to get NewsAPI sources: {str(e)}")
            return []
    
    def get_rate_limit_info(self) -> Dict[str, Any]:
        """
        Get rate limit information.
        
        Returns:
            Dictionary with rate limit details
        """
        return {
            "source": "news",
            "daily_limit": 100,
            "requests_per_day": 100,
            "max_results_per_request": 100,
            "current_usage": self._metrics["total_requests"],
            "remaining": max(0, 100 - self._metrics["total_requests"]),
        }