"""
CRUD operations for Report model
"""

from typing import Optional, List
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.report import Report
from app.schemas.report import ReportCreate, ReportUpdate


async def get_by_id(db: AsyncSession, report_id: UUID) -> Optional[Report]:
    """
    Get a report by ID
    
    Args:
        db: Database session
        report_id: Report UUID
        
    Returns:
        Report object if found, None otherwise
    """
    result = await db.execute(select(Report).where(Report.id == report_id))
    return result.scalar_one_or_none()


async def get_by_user(
    db: AsyncSession,
    user_id: UUID,
    skip: int = 0,
    limit: int = 100
) -> List[Report]:
    """
    Get reports for a specific user
    
    Args:
        db: Database session
        user_id: User UUID
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of Report objects
    """
    result = await db.execute(
        select(Report)
        .where(Report.user_id == user_id)
        .offset(skip)
        .limit(limit)
        .order_by(Report.created_at.desc())
    )
    return list(result.scalars().all())


async def get_by_user_and_type(
    db: AsyncSession,
    user_id: UUID,
    report_type: str
) -> List[Report]:
    """
    Get reports for a specific user and type
    
    Args:
        db: Database session
        user_id: User UUID
        report_type: Report type
        
    Returns:
        List of Report objects
    """
    result = await db.execute(
        select(Report)
        .where(
            and_(
                Report.user_id == user_id,
                Report.type == report_type
            )
        )
        .order_by(Report.created_at.desc())
    )
    return list(result.scalars().all())


async def get_by_status(
    db: AsyncSession,
    user_id: UUID,
    status: str
) -> List[Report]:
    """
    Get reports by status for a user
    
    Args:
        db: Database session
        user_id: User UUID
        status: Report status
        
    Returns:
        List of Report objects
    """
    result = await db.execute(
        select(Report)
        .where(
            and_(
                Report.user_id == user_id,
                Report.status == status
            )
        )
        .order_by(Report.created_at.desc())
    )
    return list(result.scalars().all())


async def get_pending_reports(db: AsyncSession) -> List[Report]:
    """
    Get all pending reports (for background processing)
    
    Args:
        db: Database session
        
    Returns:
        List of pending Report objects
    """
    result = await db.execute(
        select(Report)
        .where(Report.status == "pending")
        .order_by(Report.created_at.asc())
    )
    return list(result.scalars().all())


async def get_expired_reports(db: AsyncSession) -> List[Report]:
    """
    Get all expired reports (for cleanup)
    
    Args:
        db: Database session
        
    Returns:
        List of expired Report objects
    """
    now = datetime.utcnow()
    result = await db.execute(
        select(Report)
        .where(
            and_(
                Report.expires_at.isnot(None),
                Report.expires_at < now
            )
        )
    )
    return list(result.scalars().all())


async def count_by_user(db: AsyncSession, user_id: UUID) -> int:
    """
    Count total reports for a user
    
    Args:
        db: Database session
        user_id: User UUID
        
    Returns:
        Total count of reports
    """
    from sqlalchemy import func
    result = await db.execute(
        select(func.count(Report.id))
        .where(Report.user_id == user_id)
    )
    return result.scalar() or 0


async def create(db: AsyncSession, user_id: UUID, report_in: ReportCreate) -> Report:
    """
    Create a new report
    
    Args:
        db: Database session
        user_id: User UUID
        report_in: Report creation schema
        
    Returns:
        Created Report object
    """
    db_report = Report(
        user_id=user_id,
        **report_in.model_dump()
    )
    db.add(db_report)
    await db.commit()
    await db.refresh(db_report)
    return db_report


async def update(
    db: AsyncSession,
    report_id: UUID,
    report_in: ReportUpdate
) -> Optional[Report]:
    """
    Update a report
    
    Args:
        db: Database session
        report_id: Report UUID
        report_in: Report update schema
        
    Returns:
        Updated Report object if found, None otherwise
    """
    db_report = await get_by_id(db, report_id)
    if not db_report:
        return None
    
    update_data = report_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_report, field, value)
    
    await db.commit()
    await db.refresh(db_report)
    return db_report


async def update_status(
    db: AsyncSession,
    report_id: UUID,
    status: str,
    error_message: Optional[str] = None
) -> Optional[Report]:
    """
    Update report status
    
    Args:
        db: Database session
        report_id: Report UUID
        status: New status
        error_message: Optional error message
        
    Returns:
        Updated Report object if found, None otherwise
    """
    db_report = await get_by_id(db, report_id)
    if not db_report:
        return None
    
    db_report.status = status
    if error_message:
        db_report.error_message = error_message
    
    if status == "completed":
        db_report.completed_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(db_report)
    return db_report


async def delete(db: AsyncSession, report_id: UUID) -> bool:
    """
    Delete a report
    
    Args:
        db: Database session
        report_id: Report UUID
        
    Returns:
        True if deleted, False if not found
    """
    db_report = await get_by_id(db, report_id)
    if not db_report:
        return False
    
    await db.delete(db_report)
    await db.commit()
    return True


async def delete_expired(db: AsyncSession) -> int:
    """
    Delete all expired reports
    
    Args:
        db: Database session
        
    Returns:
        Number of reports deleted
    """
    expired_reports = await get_expired_reports(db)
    count = len(expired_reports)
    
    for report in expired_reports:
        await db.delete(report)
    
    await db.commit()
    return count