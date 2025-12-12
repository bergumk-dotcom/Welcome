"""
Structured logging configuration with JSON formatting and sensitive data filtering.
"""
import logging
import sys
import json
from typing import Any, Dict
from datetime import datetime
from pythonjsonlogger import jsonlogger
from app.core.config import settings


class SensitiveDataFilter(logging.Filter):
    """Filter to remove sensitive data from logs."""
    
    SENSITIVE_KEYS = {
        'password', 'token', 'secret', 'api_key', 'apikey',
        'authorization', 'auth', 'credential', 'private_key',
        'access_token', 'refresh_token', 'session_id'
    }
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Filter sensitive data from log record."""
        if hasattr(record, 'msg') and isinstance(record.msg, dict):
            record.msg = self._sanitize_dict(record.msg)
        
        if hasattr(record, 'args') and record.args:
            if isinstance(record.args, dict):
                record.args = self._sanitize_dict(record.args)
            elif isinstance(record.args, (list, tuple)):
                record.args = tuple(
                    self._sanitize_dict(arg) if isinstance(arg, dict) else arg
                    for arg in record.args
                )
        
        return True
    
    def _sanitize_dict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively sanitize dictionary."""
        sanitized = {}
        for key, value in data.items():
            if any(sensitive in key.lower() for sensitive in self.SENSITIVE_KEYS):
                sanitized[key] = "***REDACTED***"
            elif isinstance(value, dict):
                sanitized[key] = self._sanitize_dict(value)
            elif isinstance(value, (list, tuple)):
                sanitized[key] = [
                    self._sanitize_dict(item) if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                sanitized[key] = value
        return sanitized


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter with additional fields."""
    
    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]):
        """Add custom fields to log record."""
        super().add_fields(log_record, record, message_dict)
        
        # Add timestamp in ISO format
        log_record['timestamp'] = datetime.utcnow().isoformat()
        
        # Add log level
        log_record['level'] = record.levelname
        
        # Add logger name
        log_record['logger'] = record.name
        
        # Add environment
        log_record['environment'] = settings.ENVIRONMENT
        
        # Add service name
        log_record['service'] = 'fluffy-rabbit-hug-backend'
        
        # Add request ID if available
        if hasattr(record, 'request_id'):
            log_record['request_id'] = record.request_id
        
        # Add user ID if available
        if hasattr(record, 'user_id'):
            log_record['user_id'] = record.user_id
        
        # Add exception info if present
        if record.exc_info:
            log_record['exception'] = self.formatException(record.exc_info)
        
        # Add stack trace if present
        if record.stack_info:
            log_record['stack_trace'] = record.stack_info


class RequestContextFilter(logging.Filter):
    """Filter to add request context to logs."""
    
    def __init__(self):
        super().__init__()
        self.request_id = None
        self.user_id = None
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Add request context to log record."""
        if self.request_id:
            record.request_id = self.request_id
        if self.user_id:
            record.user_id = self.user_id
        return True
    
    def set_context(self, request_id: str = None, user_id: int = None):
        """Set request context."""
        self.request_id = request_id
        self.user_id = user_id
    
    def clear_context(self):
        """Clear request context."""
        self.request_id = None
        self.user_id = None


# Global request context filter
request_context_filter = RequestContextFilter()


def setup_logging():
    """
    Setup logging configuration for the application.
    Uses JSON formatting in production, human-readable in development.
    """
    # Determine log level
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    # Create root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Remove existing handlers
    root_logger.handlers.clear()
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    
    # Use JSON formatter in production, simple formatter in development
    if settings.ENVIRONMENT == "production":
        formatter = CustomJsonFormatter(
            '%(timestamp)s %(level)s %(logger)s %(message)s'
        )
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    console_handler.setFormatter(formatter)
    
    # Add filters
    console_handler.addFilter(SensitiveDataFilter())
    console_handler.addFilter(request_context_filter)
    
    # Add handler to root logger
    root_logger.addHandler(console_handler)
    
    # Configure specific loggers
    configure_library_loggers()
    
    # Log startup message
    root_logger.info(
        "Logging configured",
        extra={
            "environment": settings.ENVIRONMENT,
            "log_level": settings.LOG_LEVEL
        }
    )


def configure_library_loggers():
    """Configure logging for third-party libraries."""
    # Reduce noise from libraries
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("fastapi").setLevel(logging.INFO)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("elasticsearch").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    
    # Celery logging
    logging.getLogger("celery").setLevel(logging.INFO)
    logging.getLogger("celery.worker").setLevel(logging.INFO)
    logging.getLogger("celery.task").setLevel(logging.INFO)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the given name.
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class LoggerAdapter(logging.LoggerAdapter):
    """
    Custom logger adapter that adds context to all log messages.
    """
    
    def process(self, msg, kwargs):
        """Add extra context to log message."""
        # Merge extra context
        if 'extra' not in kwargs:
            kwargs['extra'] = {}
        
        kwargs['extra'].update(self.extra)
        
        return msg, kwargs


def get_logger_with_context(name: str, **context) -> LoggerAdapter:
    """
    Get a logger with additional context.
    
    Args:
        name: Logger name
        **context: Additional context to add to all log messages
    
    Returns:
        LoggerAdapter instance
    
    Example:
        logger = get_logger_with_context(__name__, user_id=123, request_id="abc")
        logger.info("User action", action="login")
    """
    logger = logging.getLogger(name)
    return LoggerAdapter(logger, context)


# Structured logging helpers
def log_api_request(
    logger: logging.Logger,
    method: str,
    path: str,
    status_code: int,
    duration: float,
    **extra
):
    """
    Log API request with structured data.
    
    Args:
        logger: Logger instance
        method: HTTP method
        path: Request path
        status_code: Response status code
        duration: Request duration in seconds
        **extra: Additional context
    """
    logger.info(
        "API request",
        extra={
            "method": method,
            "path": path,
            "status_code": status_code,
            "duration_ms": round(duration * 1000, 2),
            **extra
        }
    )


def log_database_query(
    logger: logging.Logger,
    query: str,
    duration: float,
    **extra
):
    """
    Log database query with structured data.
    
    Args:
        logger: Logger instance
        query: SQL query (truncated)
        duration: Query duration in seconds
        **extra: Additional context
    """
    logger.debug(
        "Database query",
        extra={
            "query": query[:200],  # Truncate long queries
            "duration_ms": round(duration * 1000, 2),
            **extra
        }
    )


def log_external_api_call(
    logger: logging.Logger,
    service: str,
    endpoint: str,
    status_code: int,
    duration: float,
    **extra
):
    """
    Log external API call with structured data.
    
    Args:
        logger: Logger instance
        service: Service name
        endpoint: API endpoint
        status_code: Response status code
        duration: Call duration in seconds
        **extra: Additional context
    """
    logger.info(
        "External API call",
        extra={
            "service": service,
            "endpoint": endpoint,
            "status_code": status_code,
            "duration_ms": round(duration * 1000, 2),
            **extra
        }
    )


def log_user_action(
    logger: logging.Logger,
    user_id: int,
    action: str,
    **extra
):
    """
    Log user action with structured data.
    
    Args:
        logger: Logger instance
        user_id: User ID
        action: Action performed
        **extra: Additional context
    """
    logger.info(
        "User action",
        extra={
            "user_id": user_id,
            "action": action,
            **extra
        }
    )


def log_error(
    logger: logging.Logger,
    error: Exception,
    context: str = None,
    **extra
):
    """
    Log error with structured data.
    
    Args:
        logger: Logger instance
        error: Exception instance
        context: Error context description
        **extra: Additional context
    """
    logger.error(
        f"Error: {context or str(error)}",
        extra={
            "error_type": type(error).__name__,
            "error_message": str(error),
            **extra
        },
        exc_info=True
    )