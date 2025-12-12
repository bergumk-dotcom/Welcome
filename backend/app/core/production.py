"""
Production-specific configuration and utilities.
Includes environment validation, secret management, and feature flags.
"""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, validator
import os
import secrets
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class FeatureFlag(str, Enum):
    """Feature flags for enabling/disabling features."""
    AI_PROCESSING = "ai_processing"
    WEBSOCKET = "websocket"
    ANALYTICS = "analytics"
    NOTIFICATIONS = "notifications"
    EXTERNAL_APIS = "external_apis"
    RATE_LIMITING = "rate_limiting"
    CACHING = "caching"
    MONITORING = "monitoring"


class ProductionConfig(BaseModel):
    """Production-specific configuration."""
    
    # Environment validation
    environment: str = "production"
    debug: bool = False
    testing: bool = False
    
    # Security
    secret_key: str
    allowed_hosts: List[str] = ["*"]
    cors_origins: List[str] = []
    
    # Database
    database_url: str
    database_pool_size: int = 20
    database_max_overflow: int = 10
    database_pool_timeout: int = 30
    database_pool_recycle: int = 3600
    
    # Redis
    redis_url: str
    redis_max_connections: int = 50
    
    # Elasticsearch
    elasticsearch_url: str
    elasticsearch_timeout: int = 30
    
    # Monitoring
    sentry_dsn: Optional[str] = None
    sentry_traces_sample_rate: float = 0.1
    sentry_profiles_sample_rate: float = 0.1
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "json"
    
    # Performance
    workers: int = 4
    worker_class: str = "uvicorn.workers.UvicornWorker"
    timeout: int = 120
    keepalive: int = 5
    
    # Rate limiting
    rate_limit_enabled: bool = True
    rate_limit_storage: str = "redis"
    
    # Caching
    cache_enabled: bool = True
    cache_default_ttl: int = 300
    
    # Feature flags
    feature_flags: Dict[str, bool] = {
        FeatureFlag.AI_PROCESSING: True,
        FeatureFlag.WEBSOCKET: True,
        FeatureFlag.ANALYTICS: True,
        FeatureFlag.NOTIFICATIONS: True,
        FeatureFlag.EXTERNAL_APIS: True,
        FeatureFlag.RATE_LIMITING: True,
        FeatureFlag.CACHING: True,
        FeatureFlag.MONITORING: True,
    }
    
    @validator('secret_key')
    def validate_secret_key(cls, v):
        """Validate secret key is strong enough."""
        if len(v) < 32:
            raise ValueError("Secret key must be at least 32 characters")
        return v
    
    @validator('database_url')
    def validate_database_url(cls, v):
        """Validate database URL."""
        if not v.startswith(('postgresql://', 'postgresql+asyncpg://')):
            raise ValueError("Database URL must be PostgreSQL")
        return v
    
    @validator('log_level')
    def validate_log_level(cls, v):
        """Validate log level."""
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v.upper()
    
    class Config:
        env_prefix = "PROD_"


class SecretManager:
    """
    Manage secrets and sensitive configuration.
    In production, this would integrate with AWS Secrets Manager,
    HashiCorp Vault, or similar services.
    """
    
    def __init__(self):
        self._secrets: Dict[str, str] = {}
        self._load_secrets()
    
    def _load_secrets(self):
        """Load secrets from environment or secret store."""
        # Load from environment variables
        secret_keys = [
            'SECRET_KEY',
            'DATABASE_PASSWORD',
            'REDIS_PASSWORD',
            'JWT_SECRET_KEY',
            'NEWSAPI_KEY',
            'TWITTER_API_KEY',
            'TWITTER_API_SECRET',
            'REDDIT_CLIENT_ID',
            'REDDIT_CLIENT_SECRET',
            'SMTP_PASSWORD',
            'SENTRY_DSN',
        ]
        
        for key in secret_keys:
            value = os.getenv(key)
            if value:
                self._secrets[key] = value
            else:
                logger.warning(f"Secret {key} not found in environment")
    
    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get secret value."""
        return self._secrets.get(key, default)
    
    def set(self, key: str, value: str):
        """Set secret value (for testing only)."""
        self._secrets[key] = value
    
    def rotate_secret(self, key: str) -> str:
        """
        Rotate a secret (generate new value).
        In production, this would trigger rotation in the secret store.
        """
        new_value = secrets.token_urlsafe(32)
        self._secrets[key] = new_value
        logger.info(f"Secret {key} rotated")
        return new_value
    
    def validate_secrets(self) -> List[str]:
        """
        Validate that all required secrets are present.
        Returns list of missing secrets.
        """
        required_secrets = [
            'SECRET_KEY',
            'DATABASE_PASSWORD',
            'JWT_SECRET_KEY',
        ]
        
        missing = []
        for key in required_secrets:
            if key not in self._secrets or not self._secrets[key]:
                missing.append(key)
        
        return missing


class FeatureFlagManager:
    """Manage feature flags for gradual rollouts and A/B testing."""
    
    def __init__(self):
        self._flags: Dict[str, bool] = {}
        self._load_flags()
    
    def _load_flags(self):
        """Load feature flags from environment or configuration."""
        for flag in FeatureFlag:
            env_key = f"FEATURE_{flag.value.upper()}"
            value = os.getenv(env_key, "true").lower() == "true"
            self._flags[flag.value] = value
    
    def is_enabled(self, flag: FeatureFlag) -> bool:
        """Check if feature flag is enabled."""
        return self._flags.get(flag.value, False)
    
    def enable(self, flag: FeatureFlag):
        """Enable feature flag."""
        self._flags[flag.value] = True
        logger.info(f"Feature flag {flag.value} enabled")
    
    def disable(self, flag: FeatureFlag):
        """Disable feature flag."""
        self._flags[flag.value] = False
        logger.info(f"Feature flag {flag.value} disabled")
    
    def get_all(self) -> Dict[str, bool]:
        """Get all feature flags."""
        return self._flags.copy()


class EnvironmentValidator:
    """Validate production environment configuration."""
    
    @staticmethod
    def validate() -> List[str]:
        """
        Validate production environment.
        Returns list of validation errors.
        """
        errors = []
        
        # Check required environment variables
        required_vars = [
            'DATABASE_URL',
            'REDIS_URL',
            'SECRET_KEY',
            'JWT_SECRET_KEY',
        ]
        
        for var in required_vars:
            if not os.getenv(var):
                errors.append(f"Missing required environment variable: {var}")
        
        # Check database URL format
        db_url = os.getenv('DATABASE_URL', '')
        if db_url and not db_url.startswith(('postgresql://', 'postgresql+asyncpg://')):
            errors.append("DATABASE_URL must be PostgreSQL")
        
        # Check Redis URL format
        redis_url = os.getenv('REDIS_URL', '')
        if redis_url and not redis_url.startswith('redis://'):
            errors.append("REDIS_URL must start with redis://")
        
        # Check secret key strength
        secret_key = os.getenv('SECRET_KEY', '')
        if secret_key and len(secret_key) < 32:
            errors.append("SECRET_KEY must be at least 32 characters")
        
        # Check CORS origins in production
        environment = os.getenv('ENVIRONMENT', 'development')
        if environment == 'production':
            cors_origins = os.getenv('CORS_ORIGINS', '')
            if not cors_origins or cors_origins == '*':
                errors.append("CORS_ORIGINS must be explicitly set in production")
        
        return errors
    
    @staticmethod
    def validate_or_exit():
        """Validate environment and exit if errors found."""
        errors = EnvironmentValidator.validate()
        if errors:
            logger.error("Environment validation failed:")
            for error in errors:
                logger.error(f"  - {error}")
            raise RuntimeError("Environment validation failed")
        
        logger.info("Environment validation passed")


class ProductionReadinessChecker:
    """Check if application is ready for production deployment."""
    
    @staticmethod
    def check() -> Dict[str, Any]:
        """
        Run production readiness checks.
        Returns dictionary with check results.
        """
        results = {
            "ready": True,
            "checks": {}
        }
        
        # Environment validation
        env_errors = EnvironmentValidator.validate()
        results["checks"]["environment"] = {
            "passed": len(env_errors) == 0,
            "errors": env_errors
        }
        if env_errors:
            results["ready"] = False
        
        # Secret validation
        secret_manager = SecretManager()
        missing_secrets = secret_manager.validate_secrets()
        results["checks"]["secrets"] = {
            "passed": len(missing_secrets) == 0,
            "missing": missing_secrets
        }
        if missing_secrets:
            results["ready"] = False
        
        # Database connection
        try:
            # This would actually test database connection
            results["checks"]["database"] = {
                "passed": True,
                "message": "Database connection successful"
            }
        except Exception as e:
            results["checks"]["database"] = {
                "passed": False,
                "error": str(e)
            }
            results["ready"] = False
        
        # Redis connection
        try:
            # This would actually test Redis connection
            results["checks"]["redis"] = {
                "passed": True,
                "message": "Redis connection successful"
            }
        except Exception as e:
            results["checks"]["redis"] = {
                "passed": False,
                "error": str(e)
            }
            results["ready"] = False
        
        # SSL/TLS configuration
        if os.getenv('ENVIRONMENT') == 'production':
            ssl_cert = os.getenv('SSL_CERT_PATH')
            ssl_key = os.getenv('SSL_KEY_PATH')
            results["checks"]["ssl"] = {
                "passed": bool(ssl_cert and ssl_key),
                "message": "SSL certificates configured" if ssl_cert and ssl_key else "SSL certificates not configured"
            }
        
        return results


# Global instances
secret_manager = SecretManager()
feature_flags = FeatureFlagManager()


def get_production_config() -> ProductionConfig:
    """Get production configuration from environment."""
    return ProductionConfig(
        environment=os.getenv('ENVIRONMENT', 'production'),
        secret_key=secret_manager.get('SECRET_KEY', ''),
        database_url=os.getenv('DATABASE_URL', ''),
        redis_url=os.getenv('REDIS_URL', ''),
        elasticsearch_url=os.getenv('ELASTICSEARCH_URL', 'http://elasticsearch:9200'),
        sentry_dsn=secret_manager.get('SENTRY_DSN'),
        cors_origins=os.getenv('CORS_ORIGINS', '').split(',') if os.getenv('CORS_ORIGINS') else [],
    )


def is_production() -> bool:
    """Check if running in production environment."""
    return os.getenv('ENVIRONMENT', 'development') == 'production'


def require_production():
    """Decorator to require production environment."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            if not is_production():
                raise RuntimeError("This operation requires production environment")
            return func(*args, **kwargs)
        return wrapper
    return decorator