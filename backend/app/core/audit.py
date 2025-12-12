"""
Audit logging middleware and utilities
"""

from typing import Optional, Dict, Any
from uuid import UUID
from contextlib import asynccontextmanager
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.audit_log import create_audit_log
from app.schemas.audit_log import AuditLogCreate
from app.models.user import User


def get_client_ip(request: Request) -> str:
    """
    Extract client IP address from request
    
    Args:
        request: FastAPI request object
        
    Returns:
        Client IP address
    """
    # Check for forwarded IP first (for proxies/load balancers)
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    
    # Check for real IP header
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip
    
    # Fall back to direct client
    if request.client:
        return request.client.host
    
    return "unknown"


def get_user_agent(request: Request) -> str:
    """
    Extract user agent from request
    
    Args:
        request: FastAPI request object
        
    Returns:
        User agent string
    """
    return request.headers.get("User-Agent", "unknown")


async def log_action(
    db: AsyncSession,
    user_id: Optional[UUID],
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    request_data: Optional[Dict[str, Any]] = None,
    response_data: Optional[Dict[str, Any]] = None,
    status_code: Optional[int] = None,
    error_message: Optional[str] = None
) -> None:
    """
    Log an action to the audit log
    
    Args:
        db: Database session
        user_id: User who performed the action
        action: Action performed (e.g., "create", "update", "delete")
        resource_type: Type of resource affected
        resource_id: ID of the resource affected
        ip_address: Client IP address
        user_agent: Client user agent
        request_data: Request data (sanitized)
        response_data: Response data (sanitized)
        status_code: HTTP status code
        error_message: Error message if action failed
    """
    log_entry = AuditLogCreate(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=ip_address,
        user_agent=user_agent,
        request_data=request_data,
        response_data=response_data,
        status_code=status_code,
        error_message=error_message
    )
    
    await create_audit_log(db, log_entry)


@asynccontextmanager
async def audit_context(
    db: AsyncSession,
    request: Request,
    user: Optional[User],
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None
):
    """
    Context manager for audit logging
    Automatically logs the action with request/response details
    
    Usage:
        async with audit_context(db, request, user, "create", "partner", partner_id):
            # Perform action
            result = await create_partner(...)
            yield result
    
    Args:
        db: Database session
        request: FastAPI request object
        user: Current user
        action: Action being performed
        resource_type: Type of resource
        resource_id: ID of resource (optional)
    """
    ip_address = get_client_ip(request)
    user_agent = get_user_agent(request)
    user_id = user.id if user else None
    
    error_message = None
    status_code = 200
    
    try:
        yield
    except Exception as e:
        error_message = str(e)
        status_code = 500
        raise
    finally:
        # Log the action
        await log_action(
            db=db,
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            user_agent=user_agent,
            status_code=status_code,
            error_message=error_message
        )


# Helper functions for common audit events

async def audit_create(
    db: AsyncSession,
    request: Request,
    user: User,
    resource_type: str,
    resource_id: str,
    resource_data: Optional[Dict[str, Any]] = None
) -> None:
    """Log a resource creation"""
    await log_action(
        db=db,
        user_id=user.id,
        action="create",
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request),
        request_data=resource_data,
        status_code=201
    )


async def audit_update(
    db: AsyncSession,
    request: Request,
    user: User,
    resource_type: str,
    resource_id: str,
    changes: Optional[Dict[str, Any]] = None
) -> None:
    """Log a resource update"""
    await log_action(
        db=db,
        user_id=user.id,
        action="update",
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request),
        request_data=changes,
        status_code=200
    )


async def audit_delete(
    db: AsyncSession,
    request: Request,
    user: User,
    resource_type: str,
    resource_id: str
) -> None:
    """Log a resource deletion"""
    await log_action(
        db=db,
        user_id=user.id,
        action="delete",
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request),
        status_code=200
    )


async def audit_read(
    db: AsyncSession,
    request: Request,
    user: User,
    resource_type: str,
    resource_id: Optional[str] = None
) -> None:
    """Log a sensitive resource read (optional, for high-security resources)"""
    await log_action(
        db=db,
        user_id=user.id,
        action="read",
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request),
        status_code=200
    )


async def audit_login(
    db: AsyncSession,
    request: Request,
    user_id: UUID,
    success: bool = True
) -> None:
    """Log a login attempt"""
    await log_action(
        db=db,
        user_id=user_id if success else None,
        action="login",
        resource_type="auth",
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request),
        status_code=200 if success else 401,
        error_message=None if success else "Login failed"
    )


async def audit_logout(
    db: AsyncSession,
    request: Request,
    user: User
) -> None:
    """Log a logout"""
    await log_action(
        db=db,
        user_id=user.id,
        action="logout",
        resource_type="auth",
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request),
        status_code=200
    )


async def audit_permission_denied(
    db: AsyncSession,
    request: Request,
    user: User,
    resource_type: str,
    action: str,
    required_scope: str
) -> None:
    """Log a permission denied event"""
    await log_action(
        db=db,
        user_id=user.id,
        action=action,
        resource_type=resource_type,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request),
        status_code=403,
        error_message=f"Permission denied. Required scope: {required_scope}"
    )