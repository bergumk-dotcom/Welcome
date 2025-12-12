"""
API dependencies for authentication and authorization
"""

from typing import Annotated, List, Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import decode_access_token
from app.core.permissions import Scope, has_scope, has_any_scope, has_all_scopes
from app.crud.user import get_user_by_email
from app.db.session import get_db
from app.models.user import User
from app.schemas.token import TokenData

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> User:
    """
    Dependency to get the current authenticated user from JWT token
    
    Args:
        token: JWT access token from Authorization header
        db: Database session
        
    Returns:
        Current authenticated User object
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Decode the token
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    email: str = payload.get("sub")
    if email is None:
        raise credentials_exception
    
    token_data = TokenData(email=email)
    
    # Get user from database
    user = await get_user_by_email(db, email=token_data.email)
    if user is None:
        raise credentials_exception
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    
    return user


async def get_current_user_with_scopes(
    current_user: Annotated[User, Depends(get_current_user)]
) -> User:
    """
    Dependency to get current user with their scopes populated
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User object with scopes attribute populated
    """
    # Get scopes from role if role_obj exists
    if current_user.role_obj:
        current_user.scopes = current_user.role_obj.scopes
    else:
        # Fallback to empty scopes if no role assigned
        current_user.scopes = []
    
    return current_user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)]
) -> User:
    """
    Dependency to ensure the current user is active
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current active User object
        
    Raises:
        HTTPException: If user is inactive
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


def require_scope(required_scope: Scope) -> Callable:
    """
    Dependency factory to require a specific scope
    
    Args:
        required_scope: The scope required to access the endpoint
        
    Returns:
        Dependency function that checks for the scope
    """
    async def scope_checker(
        current_user: Annotated[User, Depends(get_current_user_with_scopes)]
    ) -> User:
        """Check if user has required scope"""
        user_scopes = getattr(current_user, 'scopes', [])
        
        if not has_scope(user_scopes, required_scope):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required scope: {required_scope.value}"
            )
        
        return current_user
    
    return scope_checker


def require_any_scope(required_scopes: List[Scope]) -> Callable:
    """
    Dependency factory to require any of the specified scopes
    
    Args:
        required_scopes: List of scopes, user needs at least one
        
    Returns:
        Dependency function that checks for any of the scopes
    """
    async def scope_checker(
        current_user: Annotated[User, Depends(get_current_user_with_scopes)]
    ) -> User:
        """Check if user has any of the required scopes"""
        user_scopes = getattr(current_user, 'scopes', [])
        
        if not has_any_scope(user_scopes, required_scopes):
            scope_names = [s.value for s in required_scopes]
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required any of: {', '.join(scope_names)}"
            )
        
        return current_user
    
    return scope_checker


def require_all_scopes(required_scopes: List[Scope]) -> Callable:
    """
    Dependency factory to require all of the specified scopes
    
    Args:
        required_scopes: List of scopes, user needs all of them
        
    Returns:
        Dependency function that checks for all scopes
    """
    async def scope_checker(
        current_user: Annotated[User, Depends(get_current_user_with_scopes)]
    ) -> User:
        """Check if user has all required scopes"""
        user_scopes = getattr(current_user, 'scopes', [])
        
        if not has_all_scopes(user_scopes, required_scopes):
            scope_names = [s.value for s in required_scopes]
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required all of: {', '.join(scope_names)}"
            )
        
        return current_user
    
    return scope_checker


async def get_current_admin(
    current_user: Annotated[User, Depends(get_current_user_with_scopes)]
) -> User:
    """
    Dependency to ensure current user is an admin
    Shortcut for endpoints that require system admin access
    
    Args:
        current_user: Current authenticated user with scopes
        
    Returns:
        User object if admin
        
    Raises:
        HTTPException: If user is not an admin
    """
    user_scopes = getattr(current_user, 'scopes', [])
    
    if not has_scope(user_scopes, Scope.SYSTEM_ADMIN):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return current_user