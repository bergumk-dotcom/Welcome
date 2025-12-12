"""
Monitoring and observability with Sentry and Prometheus.
Tracks errors, performance metrics, and custom application metrics.
"""
import time
from typing import Optional, Callable
from functools import wraps
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from sentry_sdk.integrations.redis import RedisIntegration
from sentry_sdk.integrations.celery import CeleryIntegration
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    REGISTRY
)
from fastapi import Request, Response
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


# Prometheus metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

REQUEST_IN_PROGRESS = Gauge(
    'http_requests_in_progress',
    'HTTP requests currently in progress',
    ['method', 'endpoint']
)

ERROR_COUNT = Counter(
    'application_errors_total',
    'Total application errors',
    ['error_type', 'endpoint']
)

DB_QUERY_DURATION = Histogram(
    'db_query_duration_seconds',
    'Database query duration in seconds',
    ['operation']
)

DB_CONNECTION_POOL = Gauge(
    'db_connection_pool_size',
    'Database connection pool size',
    ['state']
)

CACHE_OPERATIONS = Counter(
    'cache_operations_total',
    'Total cache operations',
    ['operation', 'status']
)

WEBSOCKET_CONNECTIONS = Gauge(
    'websocket_connections_active',
    'Active WebSocket connections'
)

CELERY_TASK_DURATION = Histogram(
    'celery_task_duration_seconds',
    'Celery task duration in seconds',
    ['task_name']
)

CELERY_TASK_COUNT = Counter(
    'celery_tasks_total',
    'Total Celery tasks',
    ['task_name', 'status']
)

API_CALL_DURATION = Histogram(
    'external_api_call_duration_seconds',
    'External API call duration in seconds',
    ['service', 'endpoint']
)

API_CALL_COUNT = Counter(
    'external_api_calls_total',
    'Total external API calls',
    ['service', 'status']
)

USER_ACTIONS = Counter(
    'user_actions_total',
    'Total user actions',
    ['action_type', 'user_role']
)

AI_PROCESSING_DURATION = Histogram(
    'ai_processing_duration_seconds',
    'AI processing duration in seconds',
    ['model_type', 'operation']
)

AI_PROCESSING_COUNT = Counter(
    'ai_processing_total',
    'Total AI processing operations',
    ['model_type', 'status']
)


def init_sentry():
    """Initialize Sentry error tracking."""
    if not settings.SENTRY_DSN:
        logger.warning("Sentry DSN not configured, error tracking disabled")
        return
    
    try:
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            environment=settings.ENVIRONMENT,
            traces_sample_rate=0.1 if settings.ENVIRONMENT == "production" else 1.0,
            profiles_sample_rate=0.1 if settings.ENVIRONMENT == "production" else 1.0,
            integrations=[
                FastApiIntegration(transaction_style="endpoint"),
                SqlalchemyIntegration(),
                RedisIntegration(),
                CeleryIntegration()
            ],
            before_send=before_send_sentry,
            before_breadcrumb=before_breadcrumb_sentry,
            release=settings.VERSION if hasattr(settings, "VERSION") else None,
            attach_stacktrace=True,
            send_default_pii=False,  # Don't send PII
            max_breadcrumbs=50,
            debug=settings.ENVIRONMENT != "production"
        )
        logger.info(f"Sentry initialized for environment: {settings.ENVIRONMENT}")
    except Exception as e:
        logger.error(f"Failed to initialize Sentry: {e}")


def before_send_sentry(event, hint):
    """
    Filter and modify events before sending to Sentry.
    Remove sensitive data and filter out noise.
    """
    # Filter out specific errors
    if 'exc_info' in hint:
        exc_type, exc_value, tb = hint['exc_info']
        
        # Don't send validation errors
        if exc_type.__name__ in ['ValidationError', 'RequestValidationError']:
            return None
        
        # Don't send 404 errors
        if exc_type.__name__ == 'HTTPException' and hasattr(exc_value, 'status_code'):
            if exc_value.status_code == 404:
                return None
    
    # Remove sensitive data from request
    if 'request' in event:
        if 'headers' in event['request']:
            # Remove authorization headers
            event['request']['headers'].pop('Authorization', None)
            event['request']['headers'].pop('X-API-Key', None)
        
        if 'data' in event['request']:
            # Remove password fields
            if isinstance(event['request']['data'], dict):
                event['request']['data'].pop('password', None)
                event['request']['data'].pop('token', None)
    
    return event


def before_breadcrumb_sentry(crumb, hint):
    """Filter breadcrumbs before sending to Sentry."""
    # Don't log health check requests
    if crumb.get('category') == 'httplib' and '/health' in str(crumb.get('data', {})):
        return None
    
    return crumb


def capture_exception(error: Exception, context: Optional[dict] = None):
    """
    Capture exception with additional context.
    
    Args:
        error: Exception to capture
        context: Additional context dictionary
    """
    with sentry_sdk.push_scope() as scope:
        if context:
            for key, value in context.items():
                scope.set_context(key, value)
        
        sentry_sdk.capture_exception(error)


def capture_message(message: str, level: str = "info", context: Optional[dict] = None):
    """
    Capture message with additional context.
    
    Args:
        message: Message to capture
        level: Log level (debug, info, warning, error, fatal)
        context: Additional context dictionary
    """
    with sentry_sdk.push_scope() as scope:
        if context:
            for key, value in context.items():
                scope.set_context(key, value)
        
        sentry_sdk.capture_message(message, level=level)


def set_user_context(user_id: int, email: Optional[str] = None, username: Optional[str] = None):
    """Set user context for error tracking."""
    sentry_sdk.set_user({
        "id": user_id,
        "email": email,
        "username": username
    })


def clear_user_context():
    """Clear user context."""
    sentry_sdk.set_user(None)


class PrometheusMiddleware:
    """Middleware to collect Prometheus metrics."""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, request: Request, call_next):
        # Skip metrics endpoint
        if request.url.path == "/metrics":
            return await call_next(request)
        
        method = request.method
        endpoint = request.url.path
        
        # Track in-progress requests
        REQUEST_IN_PROGRESS.labels(method=method, endpoint=endpoint).inc()
        
        # Track request duration
        start_time = time.time()
        
        try:
            response = await call_next(request)
            status = response.status_code
            
            # Record metrics
            REQUEST_COUNT.labels(
                method=method,
                endpoint=endpoint,
                status=status
            ).inc()
            
            duration = time.time() - start_time
            REQUEST_DURATION.labels(
                method=method,
                endpoint=endpoint
            ).observe(duration)
            
            return response
        
        except Exception as e:
            # Record error
            ERROR_COUNT.labels(
                error_type=type(e).__name__,
                endpoint=endpoint
            ).inc()
            
            raise
        
        finally:
            # Decrement in-progress counter
            REQUEST_IN_PROGRESS.labels(method=method, endpoint=endpoint).dec()


def track_db_query(operation: str):
    """
    Decorator to track database query performance.
    
    Args:
        operation: Operation name (e.g., "select", "insert", "update")
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                return result
            finally:
                duration = time.time() - start_time
                DB_QUERY_DURATION.labels(operation=operation).observe(duration)
        
        return wrapper
    return decorator


def track_cache_operation(operation: str):
    """
    Decorator to track cache operations.
    
    Args:
        operation: Operation name (e.g., "get", "set", "delete")
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                result = await func(*args, **kwargs)
                CACHE_OPERATIONS.labels(
                    operation=operation,
                    status="success"
                ).inc()
                return result
            except Exception as e:
                CACHE_OPERATIONS.labels(
                    operation=operation,
                    status="error"
                ).inc()
                raise
        
        return wrapper
    return decorator


def track_api_call(service: str, endpoint: str):
    """
    Decorator to track external API calls.
    
    Args:
        service: Service name (e.g., "newsapi", "twitter")
        endpoint: Endpoint name
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                API_CALL_COUNT.labels(
                    service=service,
                    status="success"
                ).inc()
                return result
            except Exception as e:
                API_CALL_COUNT.labels(
                    service=service,
                    status="error"
                ).inc()
                raise
            finally:
                duration = time.time() - start_time
                API_CALL_DURATION.labels(
                    service=service,
                    endpoint=endpoint
                ).observe(duration)
        
        return wrapper
    return decorator


def track_ai_processing(model_type: str, operation: str):
    """
    Decorator to track AI processing operations.
    
    Args:
        model_type: Model type (e.g., "sentiment", "entity_extraction")
        operation: Operation name
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                AI_PROCESSING_COUNT.labels(
                    model_type=model_type,
                    status="success"
                ).inc()
                return result
            except Exception as e:
                AI_PROCESSING_COUNT.labels(
                    model_type=model_type,
                    status="error"
                ).inc()
                raise
            finally:
                duration = time.time() - start_time
                AI_PROCESSING_DURATION.labels(
                    model_type=model_type,
                    operation=operation
                ).observe(duration)
        
        return wrapper
    return decorator


def get_metrics() -> bytes:
    """Get Prometheus metrics in text format."""
    return generate_latest(REGISTRY)


def get_metrics_content_type() -> str:
    """Get Prometheus metrics content type."""
    return CONTENT_TYPE_LATEST