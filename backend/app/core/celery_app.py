"""
Celery application configuration
"""

from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

# Initialize Celery app
celery_app = Celery(
    "snapdev",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        "app.tasks.data_collection",
        "app.tasks.ai_processing",
    ]
)

# Celery configuration
celery_app.conf.update(
    # Task settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    
    # Task execution settings
    task_acks_late=True,  # Acknowledge tasks after execution
    task_reject_on_worker_lost=True,  # Reject tasks if worker dies
    task_track_started=True,  # Track when tasks start
    
    # Retry settings
    task_default_retry_delay=60,  # Retry after 60 seconds
    task_max_retries=3,  # Maximum 3 retries
    
    # Time limits
    task_soft_time_limit=300,  # 5 minutes soft limit
    task_time_limit=600,  # 10 minutes hard limit
    
    # Result backend settings
    result_expires=3600,  # Results expire after 1 hour
    result_backend_transport_options={
        "master_name": "mymaster",
        "visibility_timeout": 3600,
    },
    
    # Worker settings
    worker_prefetch_multiplier=1,  # Fetch one task at a time
    worker_max_tasks_per_child=1000,  # Restart worker after 1000 tasks
    
    # Beat schedule for periodic tasks
    beat_schedule={
        "fetch-data-batch-every-15-minutes": {
            "task": "app.tasks.data_collection.fetch_data_batch",
            "schedule": crontab(minute="*/15"),  # Every 15 minutes
            "options": {"queue": "data_collection"},
        },
        "update-metrics-every-hour": {
            "task": "app.tasks.ai_processing.update_metrics",
            "schedule": crontab(minute=0),  # Every hour
            "options": {"queue": "ai_processing"},
        },
    },
    
    # Task routing
    task_routes={
        "app.tasks.data_collection.*": {"queue": "data_collection"},
        "app.tasks.ai_processing.*": {"queue": "ai_processing"},
    },
)

# Optional: Configure logging
celery_app.conf.update(
    worker_log_format="[%(asctime)s: %(levelname)s/%(processName)s] %(message)s",
    worker_task_log_format="[%(asctime)s: %(levelname)s/%(processName)s] [%(task_name)s(%(task_id)s)] %(message)s",
)