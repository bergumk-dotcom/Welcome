"""
Reddit adapter for fetching posts and comments.
Uses asyncpraw for async Reddit API access.
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
import asyncpraw
from asyncpraw.exceptions import (
    RedditAPIException,
    ResponseException,
    InvalidToken,
)

from .base import (
    BaseAdapter,
    DataSourceType,
    DataSourceError,
    RateLimitError,
    AuthenticationError,
)

logger = logging.getLogger(__name__)


class RedditAdapter(BaseAdapter):
    """
    Adapter for Reddit API integration using asyncpraw.
    
    Features:
    - Search subreddits for keywords
    - Fetch posts and comments
    - Normalize to standard format
    - Handle Reddit rate limits
    """
    
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        user_agent: str,
        enabled: bool = True,
        cache_ttl: int = 3600,
        max_comments: int = 5,
        **kwargs
    ):
        """
        Initialize Reddit adapter.
        
        Args:
            client_id: Reddit app client ID
            client_secret: Reddit app client secret
            user_agent: User agent string for Reddit API
            enabled: Whether the adapter is enabled
            cache_ttl: Cache time-to-live in seconds
            max_comments: Maximum comments to fetch per post
            **kwargs: Additional configuration
        """
        super().__init__(
            source_type=DataSourceType.REDDIT,
            enabled=enabled,
            cache_ttl=cache_ttl,
            **kwargs
        )
        
        if not all([client_id, client_secret, user_agent]):
            raise ValueError("Reddit client_id, client_secret, and user_agent are required")
        
        self.client_id = client_id
        self.client_secret = client_secret
        self.user_agent = user_agent
        self.max_comments = max_comments
        self.reddit = None
        
        # Initialize client if enabled
        if self.enabled:
            try:
                self.reddit = asyncpraw.Reddit(
                    client_id=client_id,
                    client_secret=client_secret,
                    user_agent=user_agent,
                )
                logger.info("Reddit adapter initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Reddit client: {str(e)}")
                raise DataSourceError(f"Reddit initialization failed: {str(e)}")
    
    async def fetch(
        self,
        keywords: List[str],
        limit: int = 10,
        subreddits: Optional[List[str]] = None,
        time_filter: str = "week",
        sort: str = "relevance",
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch posts from Reddit.
        
        Args:
            keywords: List of keywords to search for
            limit: Maximum number of posts to return
            subreddits: List of subreddit names to search (None = all)
            time_filter: Time filter (hour, day, week, month, year, all)
            sort: Sort order (relevance, hot, top, new, comments)
            **kwargs: Additional Reddit API parameters
            
        Returns:
            List of raw post data from Reddit
            
        Raises:
            DataSourceError: If fetching fails
            RateLimitError: If rate limit is exceeded
            AuthenticationError: If authentication fails
        """
        if not self.reddit:
            raise DataSourceError("Reddit client not initialized")
        
        # Build query string from keywords
        query = " OR ".join(keywords) if keywords else None
        if not query:
            raise ValueError("At least one keyword is required")
        
        # Determine subreddit scope
        if subreddits:
            subreddit_str = "+".join(subreddits)
        else:
            subreddit_str = "all"
        
        try:
            logger.info(
                f"Fetching posts from Reddit",
                extra={
                    "query": query,
                    "subreddits": subreddit_str,
                    "limit": limit,
                    "time_filter": time_filter,
                }
            )
            
            # Get subreddit
            subreddit = await self.reddit.subreddit(subreddit_str)
            
            # Search for posts
            posts = []
            async for submission in subreddit.search(
                query=query,
                sort=sort,
                time_filter=time_filter,
                limit=limit,
            ):
                # Fetch comments for the post
                await submission.comments.replace_more(limit=0)
                top_comments = []
                
                for comment in submission.comments.list()[:self.max_comments]:
                    if hasattr(comment, 'body'):
                        top_comments.append({
                            "author": str(comment.author) if comment.author else "[deleted]",
                            "body": comment.body,
                            "score": comment.score,
                            "created_utc": comment.created_utc,
                        })
                
                # Build post data
                post_data = {
                    "id": submission.id,
                    "title": submission.title,
                    "selftext": submission.selftext,
                    "author": str(submission.author) if submission.author else "[deleted]",
                    "subreddit": str(submission.subreddit),
                    "score": submission.score,
                    "upvote_ratio": submission.upvote_ratio,
                    "num_comments": submission.num_comments,
                    "created_utc": submission.created_utc,
                    "url": f"https://reddit.com{submission.permalink}",
                    "link_url": submission.url if not submission.is_self else None,
                    "is_self": submission.is_self,
                    "comments": top_comments,
                }
                
                posts.append(post_data)
            
            logger.info(
                f"Successfully fetched {len(posts)} posts from Reddit",
                extra={"query": query, "subreddits": subreddit_str}
            )
            
            return posts
            
        except InvalidToken as e:
            raise AuthenticationError(f"Reddit authentication failed: {str(e)}")
            
        except ResponseException as e:
            if hasattr(e, 'response') and e.response.status_code == 429:
                raise RateLimitError(f"Reddit rate limit exceeded: {str(e)}")
            raise DataSourceError(f"Reddit API error: {str(e)}")
            
        except RedditAPIException as e:
            error_type = e.error_type if hasattr(e, 'error_type') else "unknown"
            if "RATELIMIT" in error_type.upper():
                raise RateLimitError(f"Reddit rate limit exceeded: {str(e)}")
            raise DataSourceError(f"Reddit API error: {str(e)}")
            
        except Exception as e:
            logger.error(f"Unexpected error fetching from Reddit: {str(e)}")
            raise DataSourceError(f"Failed to fetch from Reddit: {str(e)}")
    
    def normalize(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalize Reddit posts to standard format.
        
        Args:
            raw_data: Raw posts from Reddit
            
        Returns:
            List of normalized posts
        """
        normalized = []
        
        for post in raw_data:
            try:
                # Parse created timestamp
                created_utc = post.get("created_utc")
                if isinstance(created_utc, (int, float)):
                    published_at = datetime.fromtimestamp(created_utc)
                else:
                    published_at = datetime.utcnow()
                
                # Build content from title and selftext
                title = post.get("title", "")
                selftext = post.get("selftext", "")
                content = f"{title}\n\n{selftext}" if selftext else title
                
                # Add top comments to content
                comments = post.get("comments", [])
                if comments:
                    comment_text = "\n\nTop Comments:\n"
                    for i, comment in enumerate(comments[:3], 1):
                        comment_text += f"{i}. {comment.get('body', '')}\n"
                    content += comment_text
                
                # Build normalized item
                normalized_item = {
                    "id": f"reddit_{post.get('id', '')}",
                    "source": "reddit",
                    "title": title,
                    "content": content,
                    "url": post.get("url", ""),
                    "author": post.get("author", "Unknown"),
                    "published_at": published_at,
                    "metadata": {
                        "subreddit": post.get("subreddit"),
                        "score": post.get("score", 0),
                        "upvote_ratio": post.get("upvote_ratio", 0),
                        "num_comments": post.get("num_comments", 0),
                        "is_self": post.get("is_self", False),
                        "link_url": post.get("link_url"),
                        "comments": comments,
                    },
                    "keywords": [],  # Will be populated by caller
                }
                
                normalized.append(normalized_item)
                
            except Exception as e:
                logger.warning(
                    f"Failed to normalize Reddit post: {str(e)}",
                    extra={"post": post}
                )
                continue
        
        return normalized
    
    async def get_trending_subreddits(self, limit: int = 10) -> List[str]:
        """
        Get list of trending subreddits.
        
        Args:
            limit: Maximum number of subreddits to return
            
        Returns:
            List of subreddit names
        """
        if not self.reddit:
            return []
        
        try:
            subreddits = []
            async for subreddit in self.reddit.subreddits.popular(limit=limit):
                subreddits.append(subreddit.display_name)
            
            return subreddits
            
        except Exception as e:
            logger.error(f"Failed to get trending subreddits: {str(e)}")
            return []
    
    def get_rate_limit_info(self) -> Dict[str, Any]:
        """
        Get rate limit information.
        
        Returns:
            Dictionary with rate limit details
        """
        return {
            "source": "reddit",
            "requests_per_minute": 60,
            "note": "Reddit uses OAuth2 with dynamic rate limiting",
            "current_usage": self._metrics["total_requests"],
        }
    
    async def close(self):
        """Close the Reddit client connection."""
        if self.reddit:
            await self.reddit.close()
            logger.info("Reddit client closed")