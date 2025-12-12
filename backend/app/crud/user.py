"""
CRUD operations for User model
"""

from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import get_password_hash, verify_password


async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    """
    Get a user by email address
    
    Args:
        db: Database session
        email: User's email address
        
    Returns:
        User object if found, None otherwise
    """
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: str) -> Optional[User]:
    """
    Get a user by ID
    
    Args:
        db: Database session
        user_id: User's UUID
        
    Returns:
        User object if found, None otherwise
    """
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, user_in: UserCreate) -> User:
    """
    Create a new user
    
    Args:
        db: Database session
        user_in: User creation schema with email, password, and optional full_name
        
    Returns:
        Created User object
    """
    hashed_password = get_password_hash(user_in.password)
    db_user = User(
        email=user_in.email,
        hashed_password=hashed_password,
        full_name=user_in.full_name,
        role="user",  # Default role
        is_active=True
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def authenticate_user(db: AsyncSession, email: str, password: str) -> Optional[User]:
    """
    Authenticate a user by email and password
    
    Args:
        db: Database session
        email: User's email address
        password: Plain text password
        
    Returns:
        User object if authentication successful, None otherwise
    """
    user = await get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    if not user.is_active:
        return None
    return user


async def get_multi(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> List[User]:
    """
    Get multiple users with pagination
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of User objects
    """
    result = await db.execute(
        select(User)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def update_role(
    db: AsyncSession,
    user_id: UUID,
    role_id: UUID
) -> Optional[User]:
    """
    Update a user's role
    
    Args:
        db: Database session
        user_id: User UUID
        role_id: Role UUID
        
    Returns:
        Updated User object or None if not found
    """
    user = await get_user_by_id(db, str(user_id))
    if not user:
        return None
    
    user.role_id = role_id
    await db.commit()
    await db.refresh(user)
    return user