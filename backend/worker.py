"""
Celery worker entry point

This script starts the Celery worker that processes background tasks.

Usage:
    # Start worker
    celery -A worker.celery_app worker --loglevel=info

    # Start worker with specific queues
    celery -A worker.celery_app worker --loglevel=info -Q data_collection,ai_processing

    # Start beat scheduler (for periodic tasks)
    celery -A worker.celery_app beat --loglevel=info

    # Start both worker and beat
    celery -A worker.celery_app worker --beat --loglevel=info

    # Start Flower (monitoring UI)
    celery -A worker.celery_app flower --port=5555
"""

import logging
import sys
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('celery_worker.log')
    ]
)

logger = logging.getLogger(__name__)

# Import Celery app
from app.core.celery_app import celery_app

# Import all tasks to ensure they're registered
from app.tasks import data_collection, ai_processing

logger.info("Celery worker initialized")
logger.info(f"Registered tasks: {list(celery_app.tasks.keys())}")

# Export celery_app for Celery CLI
__all__ = ['celery_app']

if __name__ == '__main__':
    # This allows running the worker directly with: python worker.py
    # However, it's recommended to use the celery command instead
    logger.info("Starting Celery worker...")
    celery_app.worker_main([
        'worker',
        '--loglevel=info',
        '--concurrency=4',
        '--max-tasks-per-child=100'
    ])