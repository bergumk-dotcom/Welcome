"""
User preferences endpoints
"""

from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.user_preferences import UserPreferences, UserPreferencesUpdate
from app.crud.user_preferences import user_preferences as preferences_crud
from app.core.audit import log_action

router = APIRouter()


@router.get("/", response_model=UserPreferences)
async def get_preferences(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """
    Get user's notification preferences
    
    Creates default preferences if they don't exist
    """
    preferences = await preferences_crud.get_or_create(db=db, user_id=current_user.id)
    return preferences


@router.patch("/", response_model=UserPreferences)
async def update_preferences(
    preferences_update: UserPreferencesUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """
    Update user's notification preferences
    
    - **email_notifications**: Enable/disable email notifications
    - **in_app_notifications**: Enable/disable in-app notifications
    - **notification_types**: Dictionary of notification types and their enabled status
    """
    # Ensure preferences exist
    await preferences_crud.get_or_create(db=db, user_id=current_user.id)
    
    # Update preferences
    preferences = await preferences_crud.update(
        db=db,
        user_id=current_user.id,
        email_notifications=preferences_update.email_notifications,
        in_app_notifications=preferences_update.in_app_notifications,
        notification_types=preferences_update.notification_types
    )
    
    if not preferences:
        raise HTTPException(status_code=404, detail="Preferences not found")
    
    await log_action(
        db=db,
        user_id=current_user.id,
        action="update_preferences",
        resource_type="user_preferences",
        resource_id=preferences.id,
        details={
            "email_notifications": preferences.email_notifications,
            "in_app_notifications": preferences.in_app_notifications
        }
    )
    
    return preferences


@router.post("/reset", response_model=UserPreferences)
async def reset_preferences(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """
    Reset preferences to default values
    
    All notification types will be enabled
    """
    preferences = await preferences_crud.reset_to_defaults(db=db, user_id=current_user.id)
    
    if not preferences:
        # Create if doesn't exist
        preferences = await preferences_crud.create(db=db, user_id=current_user.id)
    
    await log_action(
        db=db,
        user_id=current_user.id,
        action="reset_preferences",
        resource_type="user_preferences",
        resource_id=preferences.id
    )
    
    return preferences