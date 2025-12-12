"""
CRUD operations for MonitoredKeyword model
"""

from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.monitored_keyword import MonitoredKeyword, KeywordCategory
from app.schemas.monitored_keyword import MonitoredKeywordCreate, MonitoredKeywordUpdate


async def get_by_id(db: AsyncSession, keyword_id: UUID) -> Optional[MonitoredKeyword]:
    """
    Get a monitored keyword by ID
    
    Args:
        db: Database session
        keyword_id: Keyword UUID
        
    Returns:
        MonitoredKeyword object if found, None otherwise
    """
    result = await db.execute(select(MonitoredKeyword).where(MonitoredKeyword.id == keyword_id))
    return result.scalar_one_or_none()


async def get_multi(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> list[MonitoredKeyword]:
    """
    Get multiple monitored keywords with pagination
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of MonitoredKeyword objects
    """
    result = await db.execute(
        select(MonitoredKeyword)
        .offset(skip)
        .limit(limit)
        .order_by(MonitoredKeyword.created_at.desc())
    )
    return list(result.scalars().all())


async def get_active(db: AsyncSession) -> list[MonitoredKeyword]:
    """
    Get all active monitored keywords
    
    Args:
        db: Database session
        
    Returns:
        List of active MonitoredKeyword objects
    """
    result = await db.execute(
        select(MonitoredKeyword)
        .where(MonitoredKeyword.is_active == True)
        .order_by(MonitoredKeyword.term)
    )
    return list(result.scalars().all())


async def get_by_category(
    db: AsyncSession,
    category: KeywordCategory
) -> list[MonitoredKeyword]:
    """
    Get monitored keywords by category
    
    Args:
        db: Database session
        category: Keyword category
        
    Returns:
        List of MonitoredKeyword objects
    """
    result = await db.execute(
        select(MonitoredKeyword)
        .where(MonitoredKeyword.category == category)
        .order_by(MonitoredKeyword.term)
    )
    return list(result.scalars().all())


async def create(db: AsyncSession, keyword_in: MonitoredKeywordCreate) -> MonitoredKeyword:
    """
    Create a new monitored keyword
    
    Args:
        db: Database session
        keyword_in: Keyword creation schema
        
    Returns:
        Created MonitoredKeyword object
    """
    db_keyword = MonitoredKeyword(**keyword_in.model_dump())
    db.add(db_keyword)
    await db.commit()
    await db.refresh(db_keyword)
    return db_keyword


async def update(
    db: AsyncSession,
    keyword_id: UUID,
    keyword_in: MonitoredKeywordUpdate
) -> Optional[MonitoredKeyword]:
    """
    Update a monitored keyword
    
    Args:
        db: Database session
        keyword_id: Keyword UUID
        keyword_in: Keyword update schema
        
    Returns:
        Updated MonitoredKeyword object if found, None otherwise
    """
    db_keyword = await get_by_id(db, keyword_id)
    if not db_keyword:
        return None
    
    update_data = keyword_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_keyword, field, value)
    
    await db.commit()
    await db.refresh(db_keyword)
    return db_keyword


async def delete(db: AsyncSession, keyword_id: UUID) -> bool:
    """
    Delete a monitored keyword
    
    Args:
        db: Database session
        keyword_id: Keyword UUID
        
    Returns:
        True if deleted, False if not found
    """
    db_keyword = await get_by_id(db, keyword_id)
    if not db_keyword:
        return False
    
    await db.delete(db_keyword)
    await db.commit()
    return True