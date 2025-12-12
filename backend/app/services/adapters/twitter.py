"""
Twitter/X adapter for fetching tweets.
Uses tweepy for Twitter API v2 access.
Essential tier: 500k tweets/month read limit
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging
import tweepy
from tweepy.errors import (
    TweepyException,
    Unauthorized,
    TooManyRequests,
    BadRequest,
)

from .base import (
    BaseAdapter,
    DataSourceType,
    DataSourceError,
    RateLimitError,
    AuthenticationError,
)

logger = logging.getLogger(__name__)


class TwitterAdapter(BaseAdapter):
    """
    Adapter for Twitter API v2 integration using tweepy.
    
    Features:
    - Search tweets by keywords
    - Fetch tweet content and user info
    - Normalize to standard format
    - Handle Twitter rate limits (Essential tier: 500k tweets/month)
    """
    
    def __init__(
        self,
        bearer_token: str,
        enabled: bool = True,
        cache_ttl: int = 3600,
        **kwargs
    ):
        """
        Initialize Twitter adapter.
        
        Args:
            bearer_token: Twitter API v2 Bearer Token
            enabled: Whether the adapter is enabled
            cache_ttl: Cache time-to-live in seconds
            **kwargs: Additional configuration
        """
        super().__init__(
            source_type=DataSourceType.TWITTER,
            enabled=enabled,
            cache_ttl=cache_ttl,
            **kwargs
        )
        
        if not bearer_token:
            raise ValueError("Twitter bearer token is required")
        
        self.bearer_token = bearer_token
        self.client = None
        
        # Initialize client if enabled
        if self.enabled:
            try:
                self.client = tweepy.Client(
                    bearer_token=bearer_token,
                    wait_on_rate_limit=False,
                )
                logger.info("Twitter adapter initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Twitter client: {str(e)}")
                raise DataSourceError(f"Twitter initialization failed: {str(e)}")
    
    async def fetch(
        self,
        keywords: List[str],
        limit: int = 10,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        exclude_retweets: bool = True,
        exclude_replies: bool = False,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch tweets from Twitter API v2.
        
        Args:
            keywords: List of keywords to search for
            limit: Maximum number of tweets to return (max 100 per request)
            start_time: Start time for tweets (last 7 days for Essential tier)
            end_time: End time for tweets
            exclude_retweets: Whether to exclude retweets
            exclude_replies: Whether to exclude replies
            **kwargs: Additional Twitter API parameters
            
        Returns:
            List of raw tweet data from Twitter
            
        Raises:
            DataSourceError: If fetching fails
            RateLimitError: If rate limit is exceeded
            AuthenticationError: If authentication fails
        """
        if not self.client:
            raise DataSourceError("Twitter client not initialized")
        
        # Build query string from keywords
        query_parts = []
        for keyword in keywords:
            query_parts.append(keyword)
        
        query = " OR ".join(query_parts) if query_parts else None
        if not query:
            raise ValueError("At least one keyword is required")
        
        # Add filters to query
        if exclude_retweets:
            query += " -is:retweet"
        if exclude_replies:
            query += " -is:reply"
        
        # Set default time range (last 7 days for Essential tier)
        if not start_time:
            start_time = datetime.utcnow() - timedelta(days=7)
        if not end_time:
            end_time = datetime.utcnow()
        
        # Limit to max 100 results per Twitter API constraint
        max_results = min(limit, 100)
        
        try:
            logger.info(
                f"Fetching tweets from Twitter",
                extra={
                    "query": query,
                    "limit": max_results,
                    "start_time": start_time.isoformat(),
                    "end_time": end_time.isoformat(),
                }
            )
            
            # Search recent tweets
            response = self.client.search_recent_tweets(
                query=query,
                max_results=max_results,
                start_time=start_time,
                end_time=end_time,
                tweet_fields=[
                    "created_at",
                    "author_id",
                    "public_metrics",
                    "entities",
                    "referenced_tweets",
                    "lang",
                ],
                user_fields=["username", "name", "verified"],
                expansions=["author_id"],
            )
            
            # Check if we got results
            if not response.data:
                logger.info("No tweets found for query", extra={"query": query})
                return []
            
            # Build user lookup dictionary
            users = {}
            if response.includes and "users" in response.includes:
                for user in response.includes["users"]:
                    users[user.id] = {
                        "username": user.username,
                        "name": user.name,
                        "verified": getattr(user, "verified", False),
                    }
            
            # Process tweets
            tweets = []
            for tweet in response.data:
                # Get user info
                user_info = users.get(tweet.author_id, {
                    "username": "unknown",
                    "name": "Unknown",
                    "verified": False,
                })
                
                # Build tweet data
                tweet_data = {
                    "id": tweet.id,
                    "text": tweet.text,
                    "author_id": tweet.author_id,
                    "username": user_info["username"],
                    "author_name": user_info["name"],
                    "verified": user_info["verified"],
                    "created_at": tweet.created_at,
                    "lang": getattr(tweet, "lang", "en"),
                    "url": f"https://twitter.com/{user_info['username']}/status/{tweet.id}",
                    "public_metrics": tweet.public_metrics if hasattr(tweet, "public_metrics") else {},
                    "entities": tweet.entities if hasattr(tweet, "entities") else {},
                    "referenced_tweets": tweet.referenced_tweets if hasattr(tweet, "referenced_tweets") else [],
                }
                
                tweets.append(tweet_data)
            
            logger.info(
                f"Successfully fetched {len(tweets)} tweets from Twitter",
                extra={"query": query}
            )
            
            return tweets
            
        except Unauthorized as e:
            raise AuthenticationError(f"Twitter authentication failed: {str(e)}")
            
        except TooManyRequests as e:
            raise RateLimitError(f"Twitter rate limit exceeded: {str(e)}")
            
        except BadRequest as e:
            raise DataSourceError(f"Twitter API bad request: {str(e)}")
            
        except TweepyException as e:
            raise DataSourceError(f"Twitter API error: {str(e)}")
            
        except Exception as e:
            logger.error(f"Unexpected error fetching from Twitter: {str(e)}")
            raise DataSourceError(f"Failed to fetch from Twitter: {str(e)}")
    
    def normalize(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalize Twitter tweets to standard format.
        
        Args:
            raw_data: Raw tweets from Twitter
            
        Returns:
            List of normalized tweets
        """
        normalized = []
        
        for tweet in raw_data:
            try:
                # Parse created timestamp
                created_at = tweet.get("created_at")
                if isinstance(created_at, str):
                    # Twitter returns ISO 8601 format
                    published_at = datetime.fromisoformat(
                        created_at.replace("Z", "+00:00")
                    )
                elif isinstance(created_at, datetime):
                    published_at = created_at
                else:
                    published_at = datetime.utcnow()
                
                # Get public metrics
                metrics = tweet.get("public_metrics", {})
                
                # Build normalized item
                normalized_item = {
                    "id": f"twitter_{tweet.get('id', '')}",
                    "source": "twitter",
                    "title": f"Tweet by @{tweet.get('username', 'unknown')}",
                    "content": tweet.get("text", ""),
                    "url": tweet.get("url", ""),
                    "author": f"@{tweet.get('username', 'unknown')}",
                    "published_at": published_at,
                    "metadata": {
                        "author_name": tweet.get("author_name"),
                        "author_id": tweet.get("author_id"),
                        "verified": tweet.get("verified", False),
                        "lang": tweet.get("lang", "en"),
                        "retweet_count": metrics.get("retweet_count", 0),
                        "reply_count": metrics.get("reply_count", 0),
                        "like_count": metrics.get("like_count", 0),
                        "quote_count": metrics.get("quote_count", 0),
                        "impression_count": metrics.get("impression_count", 0),
                        "entities": tweet.get("entities", {}),
                        "referenced_tweets": tweet.get("referenced_tweets", []),
                    },
                    "keywords": [],  # Will be populated by caller
                }
                
                normalized.append(normalized_item)
                
            except Exception as e:
                logger.warning(
                    f"Failed to normalize tweet: {str(e)}",
                    extra={"tweet": tweet}
                )
                continue
        
        return normalized
    
    def get_rate_limit_info(self) -> Dict[str, Any]:
        """
        Get rate limit information.
        
        Returns:
            Dictionary with rate limit details
        """
        return {
            "source": "twitter",
            "monthly_limit": 500000,  # Essential tier
            "requests_per_15min": 450,  # App rate limit
            "tweets_per_request": 100,
            "note": "Essential tier: 500k tweets/month read limit",
            "current_usage": self._metrics["total_requests"],
        }
    
    async def get_user_tweets(
        self,
        username: str,
        limit: int = 10,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Get tweets from a specific user.
        
        Args:
            username: Twitter username (without @)
            limit: Maximum number of tweets to return
            **kwargs: Additional parameters
            
        Returns:
            List of tweets from the user
        """
        if not self.client:
            raise DataSourceError("Twitter client not initialized")
        
        try:
            # Get user by username
            user = self.client.get_user(username=username)
            if not user.data:
                return []
            
            # Get user's tweets
            response = self.client.get_users_tweets(
                id=user.data.id,
                max_results=min(limit, 100),
                tweet_fields=["created_at", "public_metrics", "entities"],
            )
            
            if not response.data:
                return []
            
            # Convert to standard format
            tweets = []
            for tweet in response.data:
                tweets.append({
                    "id": tweet.id,
                    "text": tweet.text,
                    "author_id": user.data.id,
                    "username": username,
                    "author_name": user.data.name,
                    "created_at": tweet.created_at,
                    "url": f"https://twitter.com/{username}/status/{tweet.id}",
                    "public_metrics": tweet.public_metrics if hasattr(tweet, "public_metrics") else {},
                })
            
            return tweets
            
        except Exception as e:
            logger.error(f"Failed to get user tweets: {str(e)}")
            raise DataSourceError(f"Failed to get user tweets: {str(e)}")