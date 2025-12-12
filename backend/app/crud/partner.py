"""
CRUD operations for Partner model
"""

from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.partner import Partner
from app.schemas.partner import PartnerCreate, PartnerUpdate


async def get_by_id(db: AsyncSession, partner_id: UUID) -> Optional[Partner]:
    """
    Get a partner by ID
    
    Args:
        db: Database session
        partner_id: Partner UUID
        
    Returns:
        Partner object if found, None otherwise
    """
    result = await db.execute(select(Partner).where(Partner.id == partner_id))
    return result.scalar_one_or_none()


async def get_by_name(db: AsyncSession, name: str) -> Optional[Partner]:
    """
    Get a partner by name
    
    Args:
        db: Database session
        name: Partner name
        
    Returns:
        Partner object if found, None otherwise
    """
    result = await db.execute(select(Partner).where(Partner.name == name))
    return result.scalar_one_or_none()


async def get_multi(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> list[Partner]:
    """
    Get multiple partners with pagination
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of Partner objects
    """
    result = await db.execute(
        select(Partner)
        .offset(skip)
        .limit(limit)
        .order_by(Partner.alignment_score.desc())
    )
    return list(result.scalars().all())


async def get_by_alignment_threshold(
    db: AsyncSession,
    min_score: float
) -> list[Partner]:
    """
    Get partners with alignment score above threshold
    
    Args:
        db: Database session
        min_score: Minimum alignment score
        
    Returns:
        List of Partner objects
    """
    result = await db.execute(
        select(Partner)
        .where(Partner.alignment_score >= min_score)
        .order_by(Partner.alignment_score.desc())
    )
    return list(result.scalars().all())


async def create(db: AsyncSession, partner_in: PartnerCreate) -> Partner:
    """
    Create a new partner
    
    Args:
        db: Database session
        partner_in: Partner creation schema
        
    Returns:
        Created Partner object
    """
    db_partner = Partner(**partner_in.model_dump())
    db.add(db_partner)
    await db.commit()
    await db.refresh(db_partner)
    return db_partner


async def update(
    db: AsyncSession,
    partner_id: UUID,
    partner_in: PartnerUpdate
) -> Optional[Partner]:
    """
    Update a partner
    
    Args:
        db: Database session
        partner_id: Partner UUID
        partner_in: Partner update schema
        
    Returns:
        Updated Partner object if found, None otherwise
    """
    db_partner = await get_by_id(db, partner_id)
    if not db_partner:
        return None
    
    update_data = partner_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_partner, field, value)
    
    await db.commit()
    await db.refresh(db_partner)
    return db_partner


async def delete(db: AsyncSession, partner_id: UUID) -> bool:
    """
    Delete a partner
    
    Args:
        db: Database session
        partner_id: Partner UUID
        
    Returns:
        True if deleted, False if not found
    """
    db_partner = await get_by_id(db, partner_id)
    if not db_partner:
        return False
    
    await db.delete(db_partner)
    await db.commit()
    return True