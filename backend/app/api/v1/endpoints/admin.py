"""
Admin API endpoints for user and system management
"""

from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_admin, get_db
from app.core.audit import audit_update
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserRoleUpdate
from app.schemas.audit_log import AuditLogResponse, AuditLogFilter
from app.schemas.common import PaginatedResponse
from app.crud import user as user_crud
from app.crud import role as role_crud
from app.crud import audit_log as audit_crud

router = APIRouter()


@router.get("/users", response_model=PaginatedResponse[UserResponse])
async def list_all_users(
    current_user: Annotated[User, Depends(get_current_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records")
) -> PaginatedResponse[UserResponse]:
    """
    List all users (admin only)
    
    Returns all users in the system with their roles and permissions.
    """
    users = await user_crud.get_multi(db, skip=skip, limit=limit)
    
    # Get total count
    all_users = await user_crud.get_multi(db, skip=0, limit=10000)
    total = len(all_users)
    
    # Populate scopes for each user
    user_responses = []
    for user in users:
        user_dict = UserResponse.model_validate(user).model_dump()
        if user.role_obj:
            user_dict['scopes'] = user.role_obj.scopes
        else:
            user_dict['scopes'] = []
        user_responses.append(UserResponse(**user_dict))
    
    return PaginatedResponse(
        items=user_responses,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user_details(
    current_user: Annotated[User, Depends(get_current_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    user_id: UUID
) -> UserResponse:
    """
    Get detailed user information (admin only)
    """
    user = await user_crud.get_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    
    user_dict = UserResponse.model_validate(user).model_dump()
    if user.role_obj:
        user_dict['scopes'] = user.role_obj.scopes
    else:
        user_dict['scopes'] = []
    
    return UserResponse(**user_dict)


@router.patch("/users/{user_id}/role", response_model=UserResponse)
async def update_user_role(
    request: Request,
    current_user: Annotated[User, Depends(get_current_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    user_id: UUID,
    role_update: UserRoleUpdate
) -> UserResponse:
    """
    Update a user's role (admin only)
    
    Changes the user's role and associated permissions.
    """
    # Verify role exists
    role = await role_crud.get_role(db, role_update.role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Role with ID {role_update.role_id} not found"
        )
    
    # Update user's role
    user = await user_crud.update_role(db, user_id=user_id, role_id=role_update.role_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    
    # Audit log the role change
    await audit_update(
        db=db,
        request=request,
        user=current_user,
        resource_type="user",
        resource_id=str(user_id),
        changes={"role_id": str(role_update.role_id), "role_name": role.name}
    )
    
    user_dict = UserResponse.model_validate(user).model_dump()
    if user.role_obj:
        user_dict['scopes'] = user.role_obj.scopes
    else:
        user_dict['scopes'] = []
    
    return UserResponse(**user_dict)


@router.get("/audit-logs", response_model=PaginatedResponse[AuditLogResponse])
async def get_audit_logs(
    current_user: Annotated[User, Depends(get_current_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    user_id: UUID | None = Query(None, description="Filter by user ID"),
    action: str | None = Query(None, description="Filter by action"),
    resource_type: str | None = Query(None, description="Filter by resource type"),
    resource_id: str | None = Query(None, description="Filter by resource ID"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records")
) -> PaginatedResponse[AuditLogResponse]:
    """
    View audit logs (admin only)
    
    Returns audit logs with optional filtering by user, action, or resource.
    """
    filters = AuditLogFilter(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        skip=skip,
        limit=limit
    )
    
    logs = await audit_crud.get_audit_logs(db, filters)
    total = await audit_crud.count_audit_logs(db, filters)
    
    return PaginatedResponse(
        items=[AuditLogResponse.model_validate(log) for log in logs],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/stats")
async def get_system_statistics(
    current_user: Annotated[User, Depends(get_current_admin)],
    db: Annotated[AsyncSession, Depends(get_db)]
):
    """
    Get system statistics (admin only)
    
    Returns aggregated statistics about the system including:
    - Total users
    - Users by role
    - Recent activity
    - System health metrics
    """
    # Get all users
    all_users = await user_crud.get_multi(db, skip=0, limit=10000)
    
    # Count users by role
    users_by_role = {}
    active_users = 0
    for user in all_users:
        if user.is_active:
            active_users += 1
        role_name = user.role
        users_by_role[role_name] = users_by_role.get(role_name, 0) + 1
    
    # Get recent audit logs (last 24 hours)
    from datetime import datetime, timedelta
    yesterday = datetime.utcnow() - timedelta(days=1)
    recent_filters = AuditLogFilter(
        start_date=yesterday,
        skip=0,
        limit=100
    )
    recent_activity = await audit_crud.get_audit_logs(db, recent_filters)
    
    # Get all roles
    roles = await role_crud.get_roles(db, skip=0, limit=100)
    
    return {
        "users": {
            "total": len(all_users),
            "active": active_users,
            "inactive": len(all_users) - active_users,
            "by_role": users_by_role
        },
        "roles": {
            "total": len(roles),
            "available": [{"id": str(r.id), "name": r.name, "description": r.description} for r in roles]
        },
        "activity": {
            "recent_actions": len(recent_activity),
            "last_24h": len(recent_activity)
        }
    }