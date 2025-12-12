"""
CRUD operations for AlertRule model
"""

from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.alert_rule import AlertRule, MetricType
from app.schemas.alert_rule import AlertRuleCreate, AlertRuleUpdate


async def get_by_id(db: AsyncSession, rule_id: UUID) -> Optional[AlertRule]:
    """
    Get an alert rule by ID
    
    Args:
        db: Database session
        rule_id: Alert rule UUID
        
    Returns:
        AlertRule object if found, None otherwise
    """
    result = await db.execute(select(AlertRule).where(AlertRule.id == rule_id))
    return result.scalar_one_or_none()


async def get_by_name(db: AsyncSession, name: str) -> Optional[AlertRule]:
    """
    Get an alert rule by name
    
    Args:
        db: Database session
        name: Alert rule name
        
    Returns:
        AlertRule object if found, None otherwise
    """
    result = await db.execute(select(AlertRule).where(AlertRule.name == name))
    return result.scalar_one_or_none()


async def get_multi(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> list[AlertRule]:
    """
    Get multiple alert rules with pagination
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of AlertRule objects
    """
    result = await db.execute(
        select(AlertRule)
        .offset(skip)
        .limit(limit)
        .order_by(AlertRule.created_at.desc())
    )
    return list(result.scalars().all())


async def get_active(db: AsyncSession) -> list[AlertRule]:
    """
    Get all active alert rules
    
    Args:
        db: Database session
        
    Returns:
        List of active AlertRule objects
    """
    result = await db.execute(
        select(AlertRule)
        .where(AlertRule.is_active == True)
        .order_by(AlertRule.name)
    )
    return list(result.scalars().all())


async def get_by_metric_type(
    db: AsyncSession,
    metric_type: MetricType
) -> list[AlertRule]:
    """
    Get alert rules by metric type
    
    Args:
        db: Database session
        metric_type: Metric type
        
    Returns:
        List of AlertRule objects
    """
    result = await db.execute(
        select(AlertRule)
        .where(AlertRule.metric_type == metric_type)
        .order_by(AlertRule.name)
    )
    return list(result.scalars().all())


async def create(db: AsyncSession, rule_in: AlertRuleCreate) -> AlertRule:
    """
    Create a new alert rule
    
    Args:
        db: Database session
        rule_in: Alert rule creation schema
        
    Returns:
        Created AlertRule object
    """
    db_rule = AlertRule(**rule_in.model_dump())
    db.add(db_rule)
    await db.commit()
    await db.refresh(db_rule)
    return db_rule


async def update(
    db: AsyncSession,
    rule_id: UUID,
    rule_in: AlertRuleUpdate
) -> Optional[AlertRule]:
    """
    Update an alert rule
    
    Args:
        db: Database session
        rule_id: Alert rule UUID
        rule_in: Alert rule update schema
        
    Returns:
        Updated AlertRule object if found, None otherwise
    """
    db_rule = await get_by_id(db, rule_id)
    if not db_rule:
        return None
    
    update_data = rule_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_rule, field, value)
    
    await db.commit()
    await db.refresh(db_rule)
    return db_rule


async def delete(db: AsyncSession, rule_id: UUID) -> bool:
    """
    Delete an alert rule
    
    Args:
        db: Database session
        rule_id: Alert rule UUID
        
    Returns:
        True if deleted, False if not found
    """
    db_rule = await get_by_id(db, rule_id)
    if not db_rule:
        return False
    
    await db.delete(db_rule)
    await db.commit()
    return True