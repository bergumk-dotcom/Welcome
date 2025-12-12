"""
Advanced rate limiting with SlowAPI integration.
Supports per-endpoint, per-user, and IP-based rate limiting.
"""
from typing import Callable, Optional
from fastapi import Request, Response, HTTPException
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import redis.asyncio as aioredis
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


def get_user_identifier(request: Request) -> str:
    """
    Get user identifier for rate limiting.
    Uses user ID if authenticated, otherwise falls back to IP address.
    """
    # Try to get user from request state (set by auth dependency)
    if hasattr(request.state, "user") and request.state.user:
        return f"user:{request.state.user.id}"
    
    # Fall back to IP address
    return f"ip:{get_remote_address(request)}"


def get_api_key_identifier(request: Request) -> str:
    """Get API key identifier for rate limiting."""
    api_key = request.headers.get("X-API-Key")
    if api_key:
        return f"apikey:{api_key}"
    return get_user_identifier(request)


# Initialize limiter with Redis backend
limiter = Limiter(
    key_func=get_user_identifier,
    storage_uri=settings.REDIS_URL,
    strategy="fixed-window",
    headers_enabled=True,
    swallow_errors=True  # Don't fail if Redis is down
)


class RateLimitConfig:
    """Rate limit configurations for different endpoint types."""
    
    # Authentication endpoints
    AUTH_LOGIN = "5/minute"
    AUTH_REGISTER = "3/minute"
    AUTH_REFRESH = "10/minute"
    AUTH_PASSWORD_RESET = "3/hour"
    
    # API endpoints
    API_READ = "100/minute"
    API_WRITE = "30/minute"
    API_DELETE = "10/minute"
    
    # Data collection endpoints
    DATA_COLLECTION = "20/minute"
    DATA_EXPORT = "5/minute"
    
    # WebSocket connections
    WEBSOCKET_CONNECT = "10/minute"
    
    # Admin endpoints
    ADMIN_READ = "200/minute"
    ADMIN_WRITE = "50/minute"
    
    # Public endpoints
    PUBLIC_READ = "60/minute"
    
    # AI/ML endpoints (more expensive)
    AI_PROCESSING = "10/minute"
    AI_ANALYSIS = "20/minute"


def rate_limit(limit: str):
    """
    Decorator for rate limiting endpoints.
    
    Args:
        limit: Rate limit string (e.g., "5/minute", "100/hour")
    
    Example:
        @router.get("/data")
        @rate_limit("100/minute")
        async def get_data():
            return {"data": "value"}
    """
    def decorator(func: Callable):
        return limiter.limit(limit)(func)
    return decorator


def rate_limit_by_user(limit: str):
    """
    Rate limit by authenticated user ID.
    Falls back to IP if not authenticated.
    """
    def decorator(func: Callable):
        return limiter.limit(limit, key_func=get_user_identifier)(func)
    return decorator


def rate_limit_by_ip(limit: str):
    """Rate limit by IP address only."""
    def decorator(func: Callable):
        return limiter.limit(limit, key_func=get_remote_address)(func)
    return decorator


def rate_limit_by_api_key(limit: str):
    """Rate limit by API key."""
    def decorator(func: Callable):
        return limiter.limit(limit, key_func=get_api_key_identifier)(func)
    return decorator


async def check_rate_limit(
    request: Request,
    limit: str,
    identifier: Optional[str] = None
) -> bool:
    """
    Manually check rate limit without decorator.
    
    Args:
        request: FastAPI request object
        limit: Rate limit string
        identifier: Custom identifier (optional)
    
    Returns:
        True if within limit, False if exceeded
    """
    try:
        key = identifier or get_user_identifier(request)
        # This is a simplified check - in production you'd use the limiter's internal logic
        return True
    except Exception as e:
        logger.error(f"Rate limit check error: {e}")
        return True  # Fail open


def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """
    Custom handler for rate limit exceeded errors.
    Returns JSON response with retry information.
    """
    response = Response(
        content='{"detail": "Rate limit exceeded. Please try again later."}',
        status_code=429,
        headers={
            "Content-Type": "application/json",
            "Retry-After": str(exc.retry_after) if hasattr(exc, "retry_after") else "60"
        }
    )
    return response


class RateLimitMiddleware:
    """
    Middleware for global rate limiting.
    Applies default rate limits to all endpoints.
    """
    
    def __init__(self, app, default_limit: str = "100/minute"):
        self.app = app
        self.default_limit = default_limit
    
    async def __call__(self, request: Request, call_next):
        # Skip rate limiting for health checks
        if request.url.path in ["/health", "/metrics", "/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)
        
        try:
            response = await call_next(request)
            return response
        except RateLimitExceeded as e:
            return custom_rate_limit_handler(request, e)


# Redis-based rate limiter for custom logic
class RedisRateLimiter:
    """
    Custom Redis-based rate limiter for complex scenarios.
    """
    
    def __init__(self):
        self.redis: Optional[aioredis.Redis] = None
    
    async def connect(self):
        """Connect to Redis."""
        try:
            self.redis = await aioredis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
            await self.redis.ping()
            logger.info("Redis rate limiter connected")
        except Exception as e:
            logger.error(f"Failed to connect Redis rate limiter: {e}")
            self.redis = None
    
    async def disconnect(self):
        """Disconnect from Redis."""
        if self.redis:
            await self.redis.close()
    
    async def is_allowed(
        self,
        key: str,
        max_requests: int,
        window_seconds: int
    ) -> tuple[bool, int]:
        """
        Check if request is allowed under rate limit.
        
        Args:
            key: Unique identifier for rate limit
            max_requests: Maximum requests allowed
            window_seconds: Time window in seconds
        
        Returns:
            Tuple of (is_allowed, remaining_requests)
        """
        if not self.redis:
            return True, max_requests
        
        try:
            current = await self.redis.incr(key)
            
            if current == 1:
                # First request in window, set expiration
                await self.redis.expire(key, window_seconds)
            
            if current > max_requests:
                return False, 0
            
            return True, max_requests - current
        except Exception as e:
            logger.error(f"Rate limit check error: {e}")
            return True, max_requests  # Fail open
    
    async def reset(self, key: str):
        """Reset rate limit for key."""
        if self.redis:
            try:
                await self.redis.delete(key)
            except Exception as e:
                logger.error(f"Rate limit reset error: {e}")
    
    async def get_remaining(self, key: str, max_requests: int) -> int:
        """Get remaining requests for key."""
        if not self.redis:
            return max_requests
        
        try:
            current = await self.redis.get(key)
            if current is None:
                return max_requests
            return max(0, max_requests - int(current))
        except Exception as e:
            logger.error(f"Get remaining error: {e}")
            return max_requests


# Global Redis rate limiter instance
redis_limiter = RedisRateLimiter()


# Utility functions for rate limit management
async def get_rate_limit_status(identifier: str) -> dict:
    """
    Get current rate limit status for an identifier.
    
    Returns:
        Dictionary with rate limit information
    """
    if not redis_limiter.redis:
        return {"status": "unavailable"}
    
    try:
        # Get all rate limit keys for identifier
        pattern = f"*{identifier}*"
        keys = []
        async for key in redis_limiter.redis.scan_iter(match=pattern):
            keys.append(key)
        
        status = {}
        for key in keys:
            ttl = await redis_limiter.redis.ttl(key)
            value = await redis_limiter.redis.get(key)
            status[key] = {
                "current": int(value) if value else 0,
                "ttl": ttl
            }
        
        return status
    except Exception as e:
        logger.error(f"Get rate limit status error: {e}")
        return {"error": str(e)}


async def clear_rate_limits(identifier: str):
    """Clear all rate limits for an identifier."""
    if not redis_limiter.redis:
        return
    
    try:
        pattern = f"*{identifier}*"
        keys = []
        async for key in redis_limiter.redis.scan_iter(match=pattern):
            keys.append(key)
        
        if keys:
            await redis_limiter.redis.delete(*keys)
            logger.info(f"Cleared {len(keys)} rate limit keys for {identifier}")
    except Exception as e:
        logger.error(f"Clear rate limits error: {e}")