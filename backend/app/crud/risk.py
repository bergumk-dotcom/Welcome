"""
CRUD operations for Risk model
"""

from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.risk import Risk, RiskSeverity, RiskStatus
from app.schemas.risk import RiskCreate, RiskUpdate


async def get_by_id(db: AsyncSession, risk_id: UUID) -> Optional[Risk]:
    """
    Get a risk by ID
    
    Args:
        db: Database session
        risk_id: Risk UUID
        
    Returns:
        Risk object if found, None otherwise
    """
    result = await db.execute(select(Risk).where(Risk.id == risk_id))
    return result.scalar_one_or_none()


async def get_multi(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> list[Risk]:
    """
    Get multiple risks with pagination
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of Risk objects
    """
    result = await db.execute(
        select(Risk)
        .offset(skip)
        .limit(limit)
        .order_by(Risk.detected_at.desc())
    )
    return list(result.scalars().all())


async def get_by_severity(
    db: AsyncSession,
    severity: RiskSeverity
) -> list[Risk]:
    """
    Get risks by severity level
    
    Args:
        db: Database session
        severity: Risk severity level
        
    Returns:
        List of Risk objects
    """
    result = await db.execute(
        select(Risk)
        .where(Risk.severity == severity)
        .order_by(Risk.detected_at.desc())
    )
    return list(result.scalars().all())


async def get_by_status(
    db: AsyncSession,
    status: RiskStatus
) -> list[Risk]:
    """
    Get risks by status
    
    Args:
        db: Database session
        status: Risk status
        
    Returns:
        List of Risk objects
    """
    result = await db.execute(
        select(Risk)
        .where(Risk.status == status)
        .order_by(Risk.detected_at.desc())
    )
    return list(result.scalars().all())


async def get_high_severity_open(db: AsyncSession) -> list[Risk]:
    """
    Get all high and critical severity risks that are still open
    
    Args:
        db: Database session
        
    Returns:
        List of Risk objects
    """
    result = await db.execute(
        select(Risk)
        .where(
            Risk.severity.in_([RiskSeverity.HIGH, RiskSeverity.CRITICAL]),
            Risk.status.in_([RiskStatus.OPEN, RiskStatus.INVESTIGATING, RiskStatus.MITIGATING])
        )
        .order_by(Risk.severity.desc(), Risk.detected_at.desc())
    )
    return list(result.scalars().all())


async def get_by_category(
    db: AsyncSession,
    category: str
) -> list[Risk]:
    """
    Get risks by category
    
    Args:
        db: Database session
        category: Risk category
        
    Returns:
        List of Risk objects
    """
    result = await db.execute(
        select(Risk)
        .where(Risk.category == category)
        .order_by(Risk.detected_at.desc())
    )
    return list(result.scalars().all())


async def create(db: AsyncSession, risk_in: RiskCreate) -> Risk:
    """
    Create a new risk
    
    Args:
        db: Database session
        risk_in: Risk creation schema
        
    Returns:
        Created Risk object
    """
    db_risk = Risk(**risk_in.model_dump())
    db.add(db_risk)
    await db.commit()
    await db.refresh(db_risk)
    return db_risk


async def update(
    db: AsyncSession,
    risk_id: UUID,
    risk_in: RiskUpdate
) -> Optional[Risk]:
    """
    Update a risk
    
    Args:
        db: Database session
        risk_id: Risk UUID
        risk_in: Risk update schema
        
    Returns:
        Updated Risk object if found, None otherwise
    """
    db_risk = await get_by_id(db, risk_id)
    if not db_risk:
        return None
    
    update_data = risk_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_risk, field, value)
    
    await db.commit()
    await db.refresh(db_risk)
    return db_risk


async def delete(db: AsyncSession, risk_id: UUID) -> bool:
    """
    Delete a risk
    
    Args:
        db: Database session
        risk_id: Risk UUID
        
    Returns:
        True if deleted, False if not found
    """
    db_risk = await get_by_id(db, risk_id)
    if not db_risk:
        return False
    
    await db.delete(db_risk)
    await db.commit()
    return True