"""
CRUD operations for AuditLog model
"""

from typing import List, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit_log import AuditLog
from app.schemas.audit_log import AuditLogCreate, AuditLogFilter


async def get_audit_log(db: AsyncSession, log_id: UUID) -> Optional[AuditLog]:
    """
    Get an audit log by ID
    
    Args:
        db: Database session
        log_id: Audit log UUID
        
    Returns:
        AuditLog object or None if not found
    """
    result = await db.execute(
        select(AuditLog).where(AuditLog.id == log_id)
    )
    return result.scalar_one_or_none()


async def get_audit_logs(
    db: AsyncSession,
    filters: AuditLogFilter
) -> List[AuditLog]:
    """
    Get list of audit logs with filtering and pagination
    
    Args:
        db: Database session
        filters: Filter parameters
        
    Returns:
        List of AuditLog objects
    """
    query = select(AuditLog)
    
    # Build filter conditions
    conditions = []
    
    if filters.user_id:
        conditions.append(AuditLog.user_id == filters.user_id)
    
    if filters.action:
        conditions.append(AuditLog.action == filters.action)
    
    if filters.resource_type:
        conditions.append(AuditLog.resource_type == filters.resource_type)
    
    if filters.resource_id:
        conditions.append(AuditLog.resource_id == filters.resource_id)
    
    if filters.start_date:
        conditions.append(AuditLog.created_at >= filters.start_date)
    
    if filters.end_date:
        conditions.append(AuditLog.created_at <= filters.end_date)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    # Apply ordering and pagination
    query = query.order_by(AuditLog.created_at.desc())
    query = query.offset(filters.skip).limit(filters.limit)
    
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_audit_logs_by_user(
    db: AsyncSession,
    user_id: UUID,
    skip: int = 0,
    limit: int = 100
) -> List[AuditLog]:
    """
    Get audit logs for a specific user
    
    Args:
        db: Database session
        user_id: User UUID
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of AuditLog objects
    """
    result = await db.execute(
        select(AuditLog)
        .where(AuditLog.user_id == user_id)
        .order_by(AuditLog.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_audit_logs_by_resource(
    db: AsyncSession,
    resource_type: str,
    resource_id: str,
    skip: int = 0,
    limit: int = 100
) -> List[AuditLog]:
    """
    Get audit logs for a specific resource
    
    Args:
        db: Database session
        resource_type: Type of resource
        resource_id: Resource identifier
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of AuditLog objects
    """
    result = await db.execute(
        select(AuditLog)
        .where(
            and_(
                AuditLog.resource_type == resource_type,
                AuditLog.resource_id == resource_id
            )
        )
        .order_by(AuditLog.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def create_audit_log(db: AsyncSession, log: AuditLogCreate) -> AuditLog:
    """
    Create a new audit log entry
    
    Args:
        db: Database session
        log: Audit log creation schema
        
    Returns:
        Created AuditLog object
    """
    db_log = AuditLog(
        user_id=log.user_id,
        action=log.action,
        resource_type=log.resource_type,
        resource_id=log.resource_id,
        ip_address=log.ip_address,
        user_agent=log.user_agent,
        request_data=log.request_data,
        response_data=log.response_data,
        status_code=log.status_code,
        error_message=log.error_message
    )
    db.add(db_log)
    await db.commit()
    await db.refresh(db_log)
    return db_log


async def count_audit_logs(
    db: AsyncSession,
    filters: AuditLogFilter
) -> int:
    """
    Count audit logs matching filters
    
    Args:
        db: Database session
        filters: Filter parameters
        
    Returns:
        Count of matching audit logs
    """
    from sqlalchemy import func
    
    query = select(func.count(AuditLog.id))
    
    # Build filter conditions
    conditions = []
    
    if filters.user_id:
        conditions.append(AuditLog.user_id == filters.user_id)
    
    if filters.action:
        conditions.append(AuditLog.action == filters.action)
    
    if filters.resource_type:
        conditions.append(AuditLog.resource_type == filters.resource_type)
    
    if filters.resource_id:
        conditions.append(AuditLog.resource_id == filters.resource_id)
    
    if filters.start_date:
        conditions.append(AuditLog.created_at >= filters.start_date)
    
    if filters.end_date:
        conditions.append(AuditLog.created_at <= filters.end_date)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    result = await db.execute(query)
    return result.scalar_one()