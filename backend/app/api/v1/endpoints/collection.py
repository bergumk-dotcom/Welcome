"""
Data Collection API endpoints
"""

from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.common import MessageResponse, CollectionStatus, CollectionHistory
from app.core.celery_app import celery_app
from app.tasks.data_collection import collect_social_media, collect_news

router = APIRouter()


@router.post("/trigger", response_model=MessageResponse)
async def trigger_collection(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    source: str = Query(..., description="Data source to collect (social, news, or all)")
) -> MessageResponse:
    """
    Manually trigger data collection
    
    Sources:
    - social: Collect social media mentions
    - news: Collect news articles
    - all: Collect from all sources
    
    This will queue collection tasks in Celery for asynchronous processing.
    """
    try:
        tasks_queued = []
        
        if source.lower() in ["social", "all"]:
            # Queue social media collection task
            task = collect_social_media.delay()
            tasks_queued.append(f"social_media:{task.id}")
        
        if source.lower() in ["news", "all"]:
            # Queue news collection task
            task = collect_news.delay()
            tasks_queued.append(f"news:{task.id}")
        
        if not tasks_queued:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid source: {source}. Must be 'social', 'news', or 'all'"
            )
        
        return MessageResponse(
            message=f"Collection tasks queued successfully: {', '.join(tasks_queued)}"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error triggering collection: {str(e)}"
        )


@router.get("/status", response_model=CollectionStatus)
async def get_collection_status(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> CollectionStatus:
    """
    Get current data collection status
    
    Returns information about:
    - Whether collection is currently running
    - Last successful collection time
    - Next scheduled collection time
    - Current status and any error messages
    """
    try:
        # Check Celery for active tasks
        inspect = celery_app.control.inspect()
        active_tasks = inspect.active()
        
        # Check if any collection tasks are running
        is_running = False
        if active_tasks:
            for worker, tasks in active_tasks.items():
                for task in tasks:
                    if task['name'] in [
                        'app.tasks.data_collection.collect_social_media',
                        'app.tasks.data_collection.collect_news'
                    ]:
                        is_running = True
                        break
        
        # Get scheduled tasks
        scheduled_tasks = inspect.scheduled()
        next_run = None
        if scheduled_tasks:
            # Find the next scheduled collection task
            for worker, tasks in scheduled_tasks.items():
                for task in tasks:
                    if task['request']['name'] in [
                        'app.tasks.data_collection.collect_social_media',
                        'app.tasks.data_collection.collect_news'
                    ]:
                        # Get the ETA (estimated time of arrival)
                        if 'eta' in task['request']:
                            next_run = task['request']['eta']
                            break
        
        # For now, we'll return a simplified status
        # In production, you'd want to store collection history in the database
        return CollectionStatus(
            is_running=is_running,
            last_run=None,  # Would come from database
            next_run=next_run,
            status="running" if is_running else "idle",
            message="Collection tasks are running" if is_running else "No active collection tasks"
        )
        
    except Exception as e:
        # If Celery is not available, return a status indicating that
        return CollectionStatus(
            is_running=False,
            last_run=None,
            next_run=None,
            status="unavailable",
            message=f"Unable to check collection status: {str(e)}"
        )


@router.get("/history", response_model=List[CollectionHistory])
async def get_collection_history(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(50, ge=1, le=500, description="Maximum number of history entries")
) -> List[CollectionHistory]:
    """
    Get data collection history
    
    Returns recent collection runs with:
    - Timestamp
    - Status (success, failed, partial)
    - Number of items collected
    - Duration
    - Any errors encountered
    
    Note: This is a placeholder implementation. In production, you would:
    1. Store collection history in a database table
    2. Query that table for historical data
    3. Return actual collection metrics
    """
    # Placeholder implementation
    # In production, you would query a collection_history table
    
    # For now, return an empty list with a note
    # You would implement proper history tracking in Sprint 4
    return []