"""
API endpoints for data source management and monitoring.
Admin-only endpoints for checking status and testing connections.
"""
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.core.permissions import require_permission
from app.services.data_source_manager import create_data_source_manager
from app.core.config import settings
from app.core.rate_limiter import get_rate_limiter

router = APIRouter()


def get_configured_manager():
    """Get a configured data source manager instance."""
    return create_data_source_manager(
        news_api_key=settings.NEWSAPI_KEY if settings.ENABLE_NEWSAPI else None,
        reddit_client_id=settings.REDDIT_CLIENT_ID if settings.ENABLE_REDDIT else None,
        reddit_client_secret=settings.REDDIT_CLIENT_SECRET if settings.ENABLE_REDDIT else None,
        reddit_user_agent=settings.REDDIT_USER_AGENT if settings.ENABLE_REDDIT else None,
        twitter_bearer_token=settings.TWITTER_BEARER_TOKEN if settings.ENABLE_TWITTER else None,
        use_mock_fallback=settings.USE_MOCK_FALLBACK,
    )


@router.get("/status", response_model=Dict[str, Any])
async def get_data_sources_status(
    current_user: User = Depends(get_current_user),
):
    """
    Get status of all data sources.
    
    Returns information about:
    - Which sources are enabled
    - Connection status
    - Usage metrics
    - Rate limit status
    
    Requires: Admin permission
    """
    # Check admin permission
    require_permission(current_user, "admin:read")
    
    try:
        # Get data source manager
        manager = get_configured_manager()
        
        # Get status from manager
        status_info = manager.get_status()
        
        # Add configuration info
        status_info["configuration"] = {
            "newsapi_enabled": settings.ENABLE_NEWSAPI,
            "reddit_enabled": settings.ENABLE_REDDIT,
            "twitter_enabled": settings.ENABLE_TWITTER,
            "mock_fallback_enabled": settings.USE_MOCK_FALLBACK,
        }
        
        # Get rate limiter status if available
        rate_limiter = get_rate_limiter()
        if rate_limiter:
            try:
                rate_limit_status = await rate_limiter.get_all_status()
                status_info["rate_limits"] = rate_limit_status
            except Exception as e:
                status_info["rate_limits"] = {"error": str(e)}
        
        return status_info
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get data source status: {str(e)}"
        )


@router.get("/usage", response_model=Dict[str, Any])
async def get_data_sources_usage(
    current_user: User = Depends(get_current_user),
):
    """
    Get API usage statistics for all data sources.
    
    Returns:
    - Total requests per source
    - Success/failure rates
    - Rate limit hits
    - Last request times
    
    Requires: Admin permission
    """
    # Check admin permission
    require_permission(current_user, "admin:read")
    
    try:
        # Get data source manager
        manager = get_configured_manager()
        
        # Get usage statistics
        usage_info = manager.get_usage()
        
        # Add rate limit info
        rate_limiter = get_rate_limiter()
        if rate_limiter:
            try:
                rate_limit_status = await rate_limiter.get_all_status()
                usage_info["rate_limit_status"] = rate_limit_status
            except Exception as e:
                usage_info["rate_limit_status"] = {"error": str(e)}
        
        return usage_info
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get usage statistics: {str(e)}"
        )


@router.post("/{source}/test", response_model=Dict[str, Any])
async def test_data_source_connection(
    source: str,
    current_user: User = Depends(get_current_user),
):
    """
    Test connection to a specific data source.
    
    Args:
        source: Data source name (news, reddit, twitter)
    
    Returns:
    - Connection status
    - Error details if connection failed
    
    Requires: Admin permission
    """
    # Check admin permission
    require_permission(current_user, "admin:write")
    
    # Validate source
    valid_sources = ["news", "reddit", "twitter"]
    if source not in valid_sources:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid source. Must be one of: {', '.join(valid_sources)}"
        )
    
    try:
        # Get data source manager
        manager = get_configured_manager()
        
        # Test connections
        test_results = await manager.test_connections()
        
        # Get result for requested source
        if source not in test_results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Data source '{source}' not configured"
            )
        
        return test_results[source]
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to test connection: {str(e)}"
        )


@router.post("/test-all", response_model=Dict[str, Any])
async def test_all_data_sources(
    current_user: User = Depends(get_current_user),
):
    """
    Test connections to all configured data sources.
    
    Returns:
    - Connection status for each source
    - Error details for failed connections
    
    Requires: Admin permission
    """
    # Check admin permission
    require_permission(current_user, "admin:write")
    
    try:
        # Get data source manager
        manager = get_configured_manager()
        
        # Test all connections
        test_results = await manager.test_connections()
        
        return {
            "results": test_results,
            "summary": {
                "total": len(test_results),
                "connected": sum(1 for r in test_results.values() if r.get("status") == "connected"),
                "failed": sum(1 for r in test_results.values() if r.get("status") == "error"),
                "rate_limited": sum(1 for r in test_results.values() if r.get("status") == "rate_limited"),
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to test connections: {str(e)}"
        )


@router.get("/rate-limits", response_model=Dict[str, Any])
async def get_rate_limits(
    current_user: User = Depends(get_current_user),
):
    """
    Get rate limit information for all data sources.
    
    Returns:
    - Current token availability
    - Capacity and refill rates
    - Time until next refill
    - Usage percentage
    
    Requires: Admin permission
    """
    # Check admin permission
    require_permission(current_user, "admin:read")
    
    try:
        rate_limiter = get_rate_limiter()
        
        if not rate_limiter:
            return {
                "error": "Rate limiter not initialized",
                "rate_limits": {}
            }
        
        # Get rate limit status for all sources
        rate_limit_status = await rate_limiter.get_all_status()
        
        return {
            "rate_limits": rate_limit_status,
            "configuration": {
                "newsapi_daily_limit": settings.NEWSAPI_DAILY_LIMIT,
                "reddit_requests_per_minute": settings.REDDIT_REQUESTS_PER_MINUTE,
                "twitter_requests_per_15min": settings.TWITTER_REQUESTS_PER_15MIN,
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get rate limits: {str(e)}"
        )


@router.post("/rate-limits/{source}/reset", response_model=Dict[str, Any])
async def reset_rate_limit(
    source: str,
    current_user: User = Depends(get_current_user),
):
    """
    Reset rate limit for a specific data source.
    
    Args:
        source: Data source name (news, reddit, twitter)
    
    Returns:
    - Success message
    
    Requires: Admin permission
    """
    # Check admin permission
    require_permission(current_user, "admin:write")
    
    # Validate source
    valid_sources = ["news", "reddit", "twitter"]
    if source not in valid_sources:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid source. Must be one of: {', '.join(valid_sources)}"
        )
    
    try:
        rate_limiter = get_rate_limiter()
        
        if not rate_limiter:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Rate limiter not initialized"
            )
        
        # Reset rate limit
        await rate_limiter.reset(source)
        
        return {
            "status": "success",
            "message": f"Rate limit reset for {source}",
            "source": source
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reset rate limit: {str(e)}"
        )


@router.get("/config", response_model=Dict[str, Any])
async def get_data_sources_config(
    current_user: User = Depends(get_current_user),
):
    """
    Get data source configuration (without sensitive API keys).
    
    Returns:
    - Which sources are enabled
    - Rate limit configurations
    - Fallback settings
    
    Requires: Admin permission
    """
    # Check admin permission
    require_permission(current_user, "admin:read")
    
    return {
        "sources": {
            "newsapi": {
                "enabled": settings.ENABLE_NEWSAPI,
                "configured": bool(settings.NEWSAPI_KEY),
                "daily_limit": settings.NEWSAPI_DAILY_LIMIT,
            },
            "reddit": {
                "enabled": settings.ENABLE_REDDIT,
                "configured": bool(settings.REDDIT_CLIENT_ID and settings.REDDIT_CLIENT_SECRET),
                "requests_per_minute": settings.REDDIT_REQUESTS_PER_MINUTE,
            },
            "twitter": {
                "enabled": settings.ENABLE_TWITTER,
                "configured": bool(settings.TWITTER_BEARER_TOKEN),
                "requests_per_15min": settings.TWITTER_REQUESTS_PER_15MIN,
            },
        },
        "settings": {
            "mock_fallback_enabled": settings.USE_MOCK_FALLBACK,
            "data_collection_interval_minutes": settings.DATA_COLLECTION_INTERVAL_MINUTES,
            "max_articles_per_keyword": settings.MAX_ARTICLES_PER_KEYWORD,
            "max_mentions_per_keyword": settings.MAX_MENTIONS_PER_KEYWORD,
        }
    }