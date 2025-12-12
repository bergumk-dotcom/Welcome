"""
CRUD operations for Role model
"""

from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.role import Role
from app.schemas.role import RoleCreate, RoleUpdate


async def get_role(db: AsyncSession, role_id: UUID) -> Optional[Role]:
    """
    Get a role by ID
    
    Args:
        db: Database session
        role_id: Role UUID
        
    Returns:
        Role object or None if not found
    """
    result = await db.execute(
        select(Role).where(Role.id == role_id)
    )
    return result.scalar_one_or_none()


async def get_role_by_name(db: AsyncSession, name: str) -> Optional[Role]:
    """
    Get a role by name
    
    Args:
        db: Database session
        name: Role name
        
    Returns:
        Role object or None if not found
    """
    result = await db.execute(
        select(Role).where(Role.name == name)
    )
    return result.scalar_one_or_none()


async def get_roles(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> List[Role]:
    """
    Get list of roles with pagination
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of Role objects
    """
    result = await db.execute(
        select(Role)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def create_role(db: AsyncSession, role: RoleCreate) -> Role:
    """
    Create a new role
    
    Args:
        db: Database session
        role: Role creation schema
        
    Returns:
        Created Role object
    """
    db_role = Role(
        name=role.name,
        description=role.description,
        scopes=role.scopes
    )
    db.add(db_role)
    await db.commit()
    await db.refresh(db_role)
    return db_role


async def update_role(
    db: AsyncSession,
    role_id: UUID,
    role_update: RoleUpdate
) -> Optional[Role]:
    """
    Update a role
    
    Args:
        db: Database session
        role_id: Role UUID
        role_update: Role update schema
        
    Returns:
        Updated Role object or None if not found
    """
    db_role = await get_role(db, role_id)
    if not db_role:
        return None
    
    update_data = role_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_role, field, value)
    
    await db.commit()
    await db.refresh(db_role)
    return db_role


async def delete_role(db: AsyncSession, role_id: UUID) -> bool:
    """
    Delete a role
    
    Args:
        db: Database session
        role_id: Role UUID
        
    Returns:
        True if deleted, False if not found
    """
    db_role = await get_role(db, role_id)
    if not db_role:
        return False
    
    await db.delete(db_role)
    await db.commit()
    return True