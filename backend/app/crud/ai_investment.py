"""
CRUD operations for AIInvestment model
"""

from typing import Optional
from uuid import UUID
from datetime import date
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.ai_investment import AIInvestment, InvestmentType
from app.schemas.ai_investment import AIInvestmentCreate, AIInvestmentUpdate


async def get_by_id(db: AsyncSession, investment_id: UUID) -> Optional[AIInvestment]:
    """
    Get an AI investment by ID
    
    Args:
        db: Database session
        investment_id: Investment UUID
        
    Returns:
        AIInvestment object if found, None otherwise
    """
    result = await db.execute(select(AIInvestment).where(AIInvestment.id == investment_id))
    return result.scalar_one_or_none()


async def get_multi(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> list[AIInvestment]:
    """
    Get multiple AI investments with pagination
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of AIInvestment objects
    """
    result = await db.execute(
        select(AIInvestment)
        .offset(skip)
        .limit(limit)
        .order_by(AIInvestment.date.desc())
    )
    return list(result.scalars().all())


async def get_by_opportunity_threshold(
    db: AsyncSession,
    min_score: float
) -> list[AIInvestment]:
    """
    Get investments with opportunity score above threshold
    
    Args:
        db: Database session
        min_score: Minimum opportunity score
        
    Returns:
        List of AIInvestment objects
    """
    result = await db.execute(
        select(AIInvestment)
        .where(AIInvestment.opportunity_score >= min_score)
        .order_by(AIInvestment.opportunity_score.desc())
    )
    return list(result.scalars().all())


async def get_by_type(
    db: AsyncSession,
    investment_type: InvestmentType
) -> list[AIInvestment]:
    """
    Get investments by type
    
    Args:
        db: Database session
        investment_type: Investment type
        
    Returns:
        List of AIInvestment objects
    """
    result = await db.execute(
        select(AIInvestment)
        .where(AIInvestment.investment_type == investment_type)
        .order_by(AIInvestment.date.desc())
    )
    return list(result.scalars().all())


async def get_by_sector(
    db: AsyncSession,
    sector: str
) -> list[AIInvestment]:
    """
    Get investments by sector
    
    Args:
        db: Database session
        sector: Investment sector
        
    Returns:
        List of AIInvestment objects
    """
    result = await db.execute(
        select(AIInvestment)
        .where(AIInvestment.sector == sector)
        .order_by(AIInvestment.date.desc())
    )
    return list(result.scalars().all())


async def get_by_date_range(
    db: AsyncSession,
    start_date: date,
    end_date: date
) -> list[AIInvestment]:
    """
    Get investments within a date range
    
    Args:
        db: Database session
        start_date: Start date
        end_date: End date
        
    Returns:
        List of AIInvestment objects
    """
    result = await db.execute(
        select(AIInvestment)
        .where(
            AIInvestment.date >= start_date,
            AIInvestment.date <= end_date
        )
        .order_by(AIInvestment.date.desc())
    )
    return list(result.scalars().all())


async def create(db: AsyncSession, investment_in: AIInvestmentCreate) -> AIInvestment:
    """
    Create a new AI investment
    
    Args:
        db: Database session
        investment_in: Investment creation schema
        
    Returns:
        Created AIInvestment object
    """
    db_investment = AIInvestment(**investment_in.model_dump())
    db.add(db_investment)
    await db.commit()
    await db.refresh(db_investment)
    return db_investment


async def update(
    db: AsyncSession,
    investment_id: UUID,
    investment_in: AIInvestmentUpdate
) -> Optional[AIInvestment]:
    """
    Update an AI investment
    
    Args:
        db: Database session
        investment_id: Investment UUID
        investment_in: Investment update schema
        
    Returns:
        Updated AIInvestment object if found, None otherwise
    """
    db_investment = await get_by_id(db, investment_id)
    if not db_investment:
        return None
    
    update_data = investment_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_investment, field, value)
    
    await db.commit()
    await db.refresh(db_investment)
    return db_investment


async def delete(db: AsyncSession, investment_id: UUID) -> bool:
    """
    Delete an AI investment
    
    Args:
        db: Database session
        investment_id: Investment UUID
        
    Returns:
        True if deleted, False if not found
    """
    db_investment = await get_by_id(db, investment_id)
    if not db_investment:
        return False
    
    await db.delete(db_investment)
    await db.commit()
    return True