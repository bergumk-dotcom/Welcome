"""
CRUD operations for PartnerMetric model
"""

from typing import Optional
from uuid import UUID
from datetime import date, datetime, timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.partner_metric import PartnerMetric
from app.schemas.partner_metric import PartnerMetricCreate, PartnerMetricUpdate


async def get_by_id(db: AsyncSession, metric_id: UUID) -> Optional[PartnerMetric]:
    """
    Get a partner metric by ID
    
    Args:
        db: Database session
        metric_id: Metric UUID
        
    Returns:
        PartnerMetric object if found, None otherwise
    """
    result = await db.execute(select(PartnerMetric).where(PartnerMetric.id == metric_id))
    return result.scalar_one_or_none()


async def get_multi(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> list[PartnerMetric]:
    """
    Get multiple partner metrics with pagination
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of PartnerMetric objects
    """
    result = await db.execute(
        select(PartnerMetric)
        .offset(skip)
        .limit(limit)
        .order_by(PartnerMetric.date.desc())
    )
    return list(result.scalars().all())


async def get_by_partner(
    db: AsyncSession,
    partner_id: UUID,
    skip: int = 0,
    limit: int = 100
) -> list[PartnerMetric]:
    """
    Get metrics for a specific partner
    
    Args:
        db: Database session
        partner_id: Partner UUID
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of PartnerMetric objects
    """
    result = await db.execute(
        select(PartnerMetric)
        .where(PartnerMetric.partner_id == partner_id)
        .offset(skip)
        .limit(limit)
        .order_by(PartnerMetric.date.desc())
    )
    return list(result.scalars().all())


async def get_by_date_range(
    db: AsyncSession,
    partner_id: UUID,
    start_date: date,
    end_date: date
) -> list[PartnerMetric]:
    """
    Get metrics for a partner within a date range
    
    Args:
        db: Database session
        partner_id: Partner UUID
        start_date: Start date
        end_date: End date
        
    Returns:
        List of PartnerMetric objects
    """
    result = await db.execute(
        select(PartnerMetric)
        .where(
            PartnerMetric.partner_id == partner_id,
            PartnerMetric.date >= start_date,
            PartnerMetric.date <= end_date
        )
        .order_by(PartnerMetric.date)
    )
    return list(result.scalars().all())


async def create(db: AsyncSession, metric_in: PartnerMetricCreate) -> PartnerMetric:
    """
    Create a new partner metric
    
    Args:
        db: Database session
        metric_in: Metric creation schema
        
    Returns:
        Created PartnerMetric object
    """
    db_metric = PartnerMetric(**metric_in.model_dump())
    db.add(db_metric)
    await db.commit()
    await db.refresh(db_metric)
    return db_metric


async def update(
    db: AsyncSession,
    metric_id: UUID,
    metric_in: PartnerMetricUpdate
) -> Optional[PartnerMetric]:
    """
    Update a partner metric
    
    Args:
        db: Database session
        metric_id: Metric UUID
        metric_in: Metric update schema
        
    Returns:
        Updated PartnerMetric object if found, None otherwise
    """
    db_metric = await get_by_id(db, metric_id)
    if not db_metric:
        return None
    
    update_data = metric_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_metric, field, value)
    
    await db.commit()
    await db.refresh(db_metric)
    return db_metric


async def delete(db: AsyncSession, metric_id: UUID) -> bool:
    """
    Delete a partner metric
    
    Args:
        db: Database session
        metric_id: Metric UUID
        
    Returns:
        True if deleted, False if not found
    """
    db_metric = await get_by_id(db, metric_id)
    if not db_metric:
        return False
    
    await db.delete(db_metric)
    await db.commit()
    return True