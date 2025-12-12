"""
Comprehensive health check endpoints for monitoring system status.
Includes readiness and liveness probes for Kubernetes/container orchestration.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
import redis.asyncio as aioredis
from elasticsearch import AsyncElasticsearch
import httpx
from typing import Dict, Any
from datetime import datetime
import logging

from app.api import deps
from app.core.config import settings
from app.db.session import AsyncSessionLocal

logger = logging.getLogger(__name__)

router = APIRouter()


async def check_database() -> Dict[str, Any]:
    """Check database connectivity and health."""
    try:
        async with AsyncSessionLocal() as db:
            # Simple query to check connection
            result = await db.execute(text("SELECT 1"))
            result.scalar()
            
            # Check connection pool
            pool = db.get_bind().pool
            pool_status = {
                "size": pool.size(),
                "checked_in": pool.checkedin(),
                "checked_out": pool.checkedout(),
                "overflow": pool.overflow(),
            }
            
            return {
                "status": "healthy",
                "response_time_ms": 0,  # Would need timing
                "pool": pool_status
            }
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


async def check_redis() -> Dict[str, Any]:
    """Check Redis connectivity and health."""
    try:
        redis_client = await aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
        
        # Ping Redis
        await redis_client.ping()
        
        # Get info
        info = await redis_client.info()
        
        await redis_client.close()
        
        return {
            "status": "healthy",
            "version": info.get("redis_version"),
            "connected_clients": info.get("connected_clients"),
            "used_memory_human": info.get("used_memory_human"),
            "uptime_days": info.get("uptime_in_days")
        }
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


async def check_elasticsearch() -> Dict[str, Any]:
    """Check Elasticsearch connectivity and health."""
    try:
        es = AsyncElasticsearch([settings.ELASTICSEARCH_URL])
        
        # Check cluster health
        health = await es.cluster.health()
        
        await es.close()
        
        return {
            "status": "healthy" if health["status"] in ["green", "yellow"] else "unhealthy",
            "cluster_status": health["status"],
            "number_of_nodes": health["number_of_nodes"],
            "active_shards": health["active_shards"]
        }
    except Exception as e:
        logger.error(f"Elasticsearch health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


async def check_external_apis() -> Dict[str, Any]:
    """Check external API connectivity."""
    results = {}
    
    # Check NewsAPI
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                "https://newsapi.org/v2/top-headlines",
                params={
                    "apiKey": settings.NEWSAPI_KEY,
                    "country": "us",
                    "pageSize": 1
                }
            )
            results["newsapi"] = {
                "status": "healthy" if response.status_code == 200 else "unhealthy",
                "status_code": response.status_code
            }
    except Exception as e:
        results["newsapi"] = {
            "status": "unhealthy",
            "error": str(e)
        }
    
    # Check other APIs as needed
    # Twitter, Reddit, etc.
    
    return results


@router.get("/health")
async def health_check():
    """
    Basic health check endpoint.
    Returns 200 if service is running.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "fluffy-rabbit-hug-backend",
        "version": getattr(settings, "VERSION", "1.0.0")
    }


@router.get("/health/live")
async def liveness_probe():
    """
    Liveness probe for Kubernetes.
    Checks if the application is running.
    Returns 200 if alive, 503 if not.
    """
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/health/ready")
async def readiness_probe():
    """
    Readiness probe for Kubernetes.
    Checks if the application is ready to serve traffic.
    Returns 200 if ready, 503 if not.
    """
    checks = {}
    all_healthy = True
    
    # Check database
    db_status = await check_database()
    checks["database"] = db_status
    if db_status["status"] != "healthy":
        all_healthy = False
    
    # Check Redis
    redis_status = await check_redis()
    checks["redis"] = redis_status
    if redis_status["status"] != "healthy":
        all_healthy = False
    
    # Check Elasticsearch
    es_status = await check_elasticsearch()
    checks["elasticsearch"] = es_status
    if es_status["status"] != "healthy":
        all_healthy = False
    
    if not all_healthy:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "not_ready",
                "checks": checks,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    return {
        "status": "ready",
        "checks": checks,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/health/detailed")
async def detailed_health_check(
    current_user: Any = Depends(deps.get_current_active_superuser)
):
    """
    Detailed health check with all system components.
    Requires admin authentication.
    """
    checks = {}
    
    # Database
    checks["database"] = await check_database()
    
    # Redis
    checks["redis"] = await check_redis()
    
    # Elasticsearch
    checks["elasticsearch"] = await check_elasticsearch()
    
    # External APIs
    checks["external_apis"] = await check_external_apis()
    
    # System info
    import psutil
    checks["system"] = {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage('/').percent
    }
    
    # Determine overall status
    critical_services = ["database", "redis"]
    overall_status = "healthy"
    
    for service in critical_services:
        if checks.get(service, {}).get("status") != "healthy":
            overall_status = "unhealthy"
            break
    
    return {
        "status": overall_status,
        "timestamp": datetime.utcnow().isoformat(),
        "checks": checks,
        "environment": settings.ENVIRONMENT
    }


@router.get("/health/startup")
async def startup_probe():
    """
    Startup probe for Kubernetes.
    Checks if the application has started successfully.
    """
    # Check critical services
    db_status = await check_database()
    
    if db_status["status"] != "healthy":
        raise HTTPException(
            status_code=503,
            detail={
                "status": "starting",
                "message": "Database not ready",
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    return {
        "status": "started",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/health/dependencies")
async def check_dependencies(
    current_user: Any = Depends(deps.get_current_active_superuser)
):
    """
    Check all external dependencies.
    Requires admin authentication.
    """
    dependencies = {}
    
    # Database
    dependencies["database"] = await check_database()
    
    # Redis
    dependencies["redis"] = await check_redis()
    
    # Elasticsearch
    dependencies["elasticsearch"] = await check_elasticsearch()
    
    # External APIs
    dependencies["external_apis"] = await check_external_apis()
    
    # Celery (check if workers are running)
    try:
        from app.core.celery_app import celery_app
        inspect = celery_app.control.inspect()
        active_workers = inspect.active()
        dependencies["celery"] = {
            "status": "healthy" if active_workers else "unhealthy",
            "active_workers": len(active_workers) if active_workers else 0
        }
    except Exception as e:
        dependencies["celery"] = {
            "status": "unhealthy",
            "error": str(e)
        }
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "dependencies": dependencies
    }


@router.get("/health/metrics")
async def health_metrics(
    current_user: Any = Depends(deps.get_current_active_superuser)
):
    """
    Get health metrics for monitoring.
    Requires admin authentication.
    """
    import psutil
    from app.db.optimization import query_monitor
    
    metrics = {
        "timestamp": datetime.utcnow().isoformat(),
        "system": {
            "cpu": {
                "percent": psutil.cpu_percent(interval=1),
                "count": psutil.cpu_count()
            },
            "memory": {
                "total": psutil.virtual_memory().total,
                "available": psutil.virtual_memory().available,
                "percent": psutil.virtual_memory().percent
            },
            "disk": {
                "total": psutil.disk_usage('/').total,
                "used": psutil.disk_usage('/').used,
                "percent": psutil.disk_usage('/').percent
            }
        },
        "database": {
            "slow_queries": len(query_monitor.get_slow_queries()),
            "total_queries": sum(
                stats["count"] 
                for stats in query_monitor.get_stats().values()
            )
        }
    }
    
    return metrics