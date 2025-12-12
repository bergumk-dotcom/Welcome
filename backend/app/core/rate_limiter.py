"""
Rate limiter using token bucket algorithm with Redis backend.
Supports distributed rate limiting across multiple workers.
"""
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import time
import logging
import redis.asyncio as aioredis
from redis.exceptions import RedisError

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Token bucket rate limiter with Redis backend.
    
    Features:
    - Token bucket algorithm for smooth rate limiting
    - Redis-based for distributed systems
    - Per-source rate limit tracking
    - Automatic quota reset
    - Configurable bucket size and refill rate
    """
    
    def __init__(
        self,
        redis_url: str,
        default_capacity: int = 100,
        default_refill_rate: float = 1.0,
        default_refill_period: int = 60,
    ):
        """
        Initialize the rate limiter.
        
        Args:
            redis_url: Redis connection URL
            default_capacity: Default bucket capacity (max tokens)
            default_refill_rate: Default tokens added per refill period
            default_refill_period: Refill period in seconds
        """
        self.redis_url = redis_url
        self.default_capacity = default_capacity
        self.default_refill_rate = default_refill_rate
        self.default_refill_period = default_refill_period
        self.redis: Optional[aioredis.Redis] = None
        
        # Source-specific configurations
        self.source_configs: Dict[str, Dict[str, Any]] = {
            "news": {
                "capacity": 100,  # 100 requests per day
                "refill_rate": 100,
                "refill_period": 86400,  # 24 hours
            },
            "reddit": {
                "capacity": 60,  # 60 requests per minute
                "refill_rate": 60,
                "refill_period": 60,  # 1 minute
            },
            "twitter": {
                "capacity": 450,  # 450 requests per 15 minutes
                "refill_rate": 450,
                "refill_period": 900,  # 15 minutes
            },
        }
    
    async def connect(self):
        """Connect to Redis."""
        if not self.redis:
            try:
                self.redis = await aioredis.from_url(
                    self.redis_url,
                    encoding="utf-8",
                    decode_responses=True,
                )
                logger.info("Rate limiter connected to Redis")
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {str(e)}")
                raise
    
    async def close(self):
        """Close Redis connection."""
        if self.redis:
            await self.redis.close()
            logger.info("Rate limiter disconnected from Redis")
    
    def _get_bucket_key(self, source: str, identifier: str = "default") -> str:
        """
        Get Redis key for rate limit bucket.
        
        Args:
            source: Data source name (news, reddit, twitter)
            identifier: Additional identifier (e.g., user_id, api_key)
            
        Returns:
            Redis key string
        """
        return f"rate_limit:{source}:{identifier}"
    
    def _get_config(self, source: str) -> Dict[str, Any]:
        """
        Get rate limit configuration for source.
        
        Args:
            source: Data source name
            
        Returns:
            Configuration dictionary
        """
        return self.source_configs.get(source, {
            "capacity": self.default_capacity,
            "refill_rate": self.default_refill_rate,
            "refill_period": self.default_refill_period,
        })
    
    async def acquire(
        self,
        source: str,
        tokens: int = 1,
        identifier: str = "default",
    ) -> bool:
        """
        Try to acquire tokens from the bucket.
        
        Args:
            source: Data source name
            tokens: Number of tokens to acquire
            identifier: Additional identifier
            
        Returns:
            True if tokens were acquired, False if rate limit exceeded
        """
        if not self.redis:
            await self.connect()
        
        config = self._get_config(source)
        key = self._get_bucket_key(source, identifier)
        
        try:
            # Get current bucket state
            bucket_data = await self.redis.hgetall(key)
            
            current_time = time.time()
            
            if bucket_data:
                # Existing bucket
                tokens_available = float(bucket_data.get("tokens", config["capacity"]))
                last_refill = float(bucket_data.get("last_refill", current_time))
            else:
                # New bucket
                tokens_available = float(config["capacity"])
                last_refill = current_time
            
            # Calculate tokens to add based on time elapsed
            time_elapsed = current_time - last_refill
            refill_periods = time_elapsed / config["refill_period"]
            tokens_to_add = refill_periods * config["refill_rate"]
            
            # Update available tokens (capped at capacity)
            tokens_available = min(
                tokens_available + tokens_to_add,
                config["capacity"]
            )
            
            # Check if we have enough tokens
            if tokens_available >= tokens:
                # Acquire tokens
                tokens_available -= tokens
                
                # Update bucket state
                await self.redis.hset(
                    key,
                    mapping={
                        "tokens": str(tokens_available),
                        "last_refill": str(current_time),
                        "capacity": str(config["capacity"]),
                    }
                )
                
                # Set expiration (2x refill period to allow for recovery)
                await self.redis.expire(key, config["refill_period"] * 2)
                
                logger.debug(
                    f"Rate limit acquired for {source}",
                    extra={
                        "source": source,
                        "tokens": tokens,
                        "remaining": tokens_available,
                    }
                )
                
                return True
            else:
                # Not enough tokens
                logger.warning(
                    f"Rate limit exceeded for {source}",
                    extra={
                        "source": source,
                        "tokens_requested": tokens,
                        "tokens_available": tokens_available,
                    }
                )
                
                return False
                
        except RedisError as e:
            logger.error(f"Redis error in rate limiter: {str(e)}")
            # Fail open - allow request if Redis is down
            return True
        except Exception as e:
            logger.error(f"Unexpected error in rate limiter: {str(e)}")
            # Fail open
            return True
    
    async def get_status(
        self,
        source: str,
        identifier: str = "default",
    ) -> Dict[str, Any]:
        """
        Get current rate limit status for a source.
        
        Args:
            source: Data source name
            identifier: Additional identifier
            
        Returns:
            Dictionary with rate limit status
        """
        if not self.redis:
            await self.connect()
        
        config = self._get_config(source)
        key = self._get_bucket_key(source, identifier)
        
        try:
            bucket_data = await self.redis.hgetall(key)
            
            if not bucket_data:
                return {
                    "source": source,
                    "tokens_available": config["capacity"],
                    "capacity": config["capacity"],
                    "refill_rate": config["refill_rate"],
                    "refill_period": config["refill_period"],
                    "last_refill": None,
                }
            
            current_time = time.time()
            tokens_available = float(bucket_data.get("tokens", config["capacity"]))
            last_refill = float(bucket_data.get("last_refill", current_time))
            
            # Calculate tokens to add based on time elapsed
            time_elapsed = current_time - last_refill
            refill_periods = time_elapsed / config["refill_period"]
            tokens_to_add = refill_periods * config["refill_rate"]
            
            # Update available tokens (capped at capacity)
            tokens_available = min(
                tokens_available + tokens_to_add,
                config["capacity"]
            )
            
            # Calculate time until next refill
            time_until_refill = config["refill_period"] - (time_elapsed % config["refill_period"])
            
            return {
                "source": source,
                "tokens_available": tokens_available,
                "capacity": config["capacity"],
                "refill_rate": config["refill_rate"],
                "refill_period": config["refill_period"],
                "last_refill": datetime.fromtimestamp(last_refill).isoformat(),
                "time_until_refill": time_until_refill,
                "usage_percentage": ((config["capacity"] - tokens_available) / config["capacity"]) * 100,
            }
            
        except Exception as e:
            logger.error(f"Error getting rate limit status: {str(e)}")
            return {
                "source": source,
                "error": str(e),
            }
    
    async def reset(
        self,
        source: str,
        identifier: str = "default",
    ):
        """
        Reset rate limit for a source.
        
        Args:
            source: Data source name
            identifier: Additional identifier
        """
        if not self.redis:
            await self.connect()
        
        key = self._get_bucket_key(source, identifier)
        
        try:
            await self.redis.delete(key)
            logger.info(f"Rate limit reset for {source}")
        except Exception as e:
            logger.error(f"Error resetting rate limit: {str(e)}")
    
    async def get_all_status(self) -> Dict[str, Any]:
        """
        Get rate limit status for all configured sources.
        
        Returns:
            Dictionary with status for each source
        """
        status = {}
        
        for source in self.source_configs.keys():
            status[source] = await self.get_status(source)
        
        return status
    
    def configure_source(
        self,
        source: str,
        capacity: int,
        refill_rate: float,
        refill_period: int,
    ):
        """
        Configure rate limits for a specific source.
        
        Args:
            source: Data source name
            capacity: Bucket capacity (max tokens)
            refill_rate: Tokens added per refill period
            refill_period: Refill period in seconds
        """
        self.source_configs[source] = {
            "capacity": capacity,
            "refill_rate": refill_rate,
            "refill_period": refill_period,
        }
        
        logger.info(
            f"Rate limit configured for {source}",
            extra={
                "capacity": capacity,
                "refill_rate": refill_rate,
                "refill_period": refill_period,
            }
        )


# Global rate limiter instance (will be initialized in app startup)
rate_limiter: Optional[RateLimiter] = None


def get_rate_limiter() -> Optional[RateLimiter]:
    """Get the global rate limiter instance."""
    return rate_limiter


def init_rate_limiter(redis_url: str) -> RateLimiter:
    """
    Initialize the global rate limiter.
    
    Args:
        redis_url: Redis connection URL
        
    Returns:
        Initialized RateLimiter instance
    """
    global rate_limiter
    rate_limiter = RateLimiter(redis_url=redis_url)
    return rate_limiter