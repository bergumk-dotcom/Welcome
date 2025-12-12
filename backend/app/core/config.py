"""
Application configuration settings
"""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings"""
    
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "SnapDev API"
    
    # Database
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str
    
    # Elasticsearch
    ELASTICSEARCH_URL: str
    ELASTICSEARCH_INDEX_MENTIONS: str = "social_mentions"
    ELASTICSEARCH_INDEX_ARTICLES: str = "news_articles"
    
    # Celery
    CELERY_BROKER_URL: str = ""  # Defaults to REDIS_URL if not set
    CELERY_RESULT_BACKEND: str = ""  # Defaults to REDIS_URL if not set
    CELERY_TASK_ALWAYS_EAGER: bool = False  # Set to True for synchronous testing
    
    # AI/ML Models
    SENTIMENT_MODEL: str = "distilbert-base-uncased-finetuned-sst-2-english"
    NER_MODEL: str = "dslim/bert-base-NER"
    MODEL_CACHE_DIR: str = "./model_cache"
    USE_GPU: bool = False  # Set to True if GPU is available
    
    # Data Collection
    DATA_COLLECTION_INTERVAL_MINUTES: int = 15
    MAX_ARTICLES_PER_KEYWORD: int = 20
    MAX_MENTIONS_PER_KEYWORD: int = 50
    
    # External API Keys
    NEWSAPI_KEY: str = ""
    REDDIT_CLIENT_ID: str = ""
    REDDIT_CLIENT_SECRET: str = ""
    REDDIT_USER_AGENT: str = "SnapDev:v1.0.0 (by /u/snapdev)"
    TWITTER_BEARER_TOKEN: str = ""
    
    # Data Source Configuration
    ENABLE_NEWSAPI: bool = False
    ENABLE_REDDIT: bool = False
    ENABLE_TWITTER: bool = False
    USE_MOCK_FALLBACK: bool = True  # Fallback to mock data if APIs fail
    
    # Rate Limiting
    NEWSAPI_DAILY_LIMIT: int = 100
    REDDIT_REQUESTS_PER_MINUTE: int = 60
    TWITTER_REQUESTS_PER_15MIN: int = 450
    
    # Risk Thresholds
    RISK_ALERT_THRESHOLD: float = 0.6  # Minimum risk score to create alert
    HIGH_RISK_THRESHOLD: float = 0.75
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # Email Configuration
    MAIL_USERNAME: str = ""
    MAIL_PASSWORD: str = ""
    MAIL_FROM: str = "noreply@snapdev.com"
    MAIL_FROM_NAME: str = "SnapDev Notifications"
    MAIL_PORT: int = 587
    MAIL_SERVER: str = "smtp.gmail.com"
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    MAIL_USE_CREDENTIALS: bool = True
    MAIL_VALIDATE_CERTS: bool = True
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="allow"
    )
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Set Celery URLs to Redis URL if not explicitly set
        if not self.CELERY_BROKER_URL:
            self.CELERY_BROKER_URL = self.REDIS_URL
        if not self.CELERY_RESULT_BACKEND:
            self.CELERY_RESULT_BACKEND = self.REDIS_URL


settings = Settings()