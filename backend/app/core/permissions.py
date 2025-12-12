"""
Permission system with scope-based RBAC
"""

from enum import Enum
from typing import List, Set


class Scope(str, Enum):
    """
    Granular permission scopes for RBAC
    Format: resource:action
    """
    # User permissions
    USERS_READ = "users:read"
    USERS_WRITE = "users:write"
    USERS_DELETE = "users:delete"
    
    # Partner permissions
    PARTNERS_READ = "partners:read"
    PARTNERS_WRITE = "partners:write"
    PARTNERS_DELETE = "partners:delete"
    
    # Investment permissions
    INVESTMENTS_READ = "investments:read"
    INVESTMENTS_WRITE = "investments:write"
    INVESTMENTS_DELETE = "investments:delete"
    
    # Risk permissions
    RISKS_READ = "risks:read"
    RISKS_WRITE = "risks:write"
    RISKS_DELETE = "risks:delete"
    
    # Configuration permissions
    CONFIG_READ = "config:read"
    CONFIG_WRITE = "config:write"
    
    # System administration
    SYSTEM_ADMIN = "system:admin"


class RoleType(str, Enum):
    """
    Predefined role types
    """
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


# Role to scopes mapping
ROLE_SCOPES: dict[RoleType, Set[Scope]] = {
    RoleType.ADMIN: {
        # Admin has all permissions
        Scope.USERS_READ,
        Scope.USERS_WRITE,
        Scope.USERS_DELETE,
        Scope.PARTNERS_READ,
        Scope.PARTNERS_WRITE,
        Scope.PARTNERS_DELETE,
        Scope.INVESTMENTS_READ,
        Scope.INVESTMENTS_WRITE,
        Scope.INVESTMENTS_DELETE,
        Scope.RISKS_READ,
        Scope.RISKS_WRITE,
        Scope.RISKS_DELETE,
        Scope.CONFIG_READ,
        Scope.CONFIG_WRITE,
        Scope.SYSTEM_ADMIN,
    },
    RoleType.ANALYST: {
        # Analyst can read everything and write to most resources
        Scope.USERS_READ,
        Scope.PARTNERS_READ,
        Scope.PARTNERS_WRITE,
        Scope.INVESTMENTS_READ,
        Scope.INVESTMENTS_WRITE,
        Scope.RISKS_READ,
        Scope.RISKS_WRITE,
        Scope.CONFIG_READ,
    },
    RoleType.VIEWER: {
        # Viewer can only read
        Scope.USERS_READ,
        Scope.PARTNERS_READ,
        Scope.INVESTMENTS_READ,
        Scope.RISKS_READ,
        Scope.CONFIG_READ,
    },
}


def get_scopes_for_role(role: RoleType) -> List[str]:
    """
    Get list of scope strings for a given role
    
    Args:
        role: Role type
        
    Returns:
        List of scope strings
    """
    return [scope.value for scope in ROLE_SCOPES.get(role, set())]


def has_scope(user_scopes: List[str], required_scope: Scope) -> bool:
    """
    Check if user has a required scope
    
    Args:
        user_scopes: List of user's scope strings
        required_scope: Required scope to check
        
    Returns:
        True if user has the scope or is admin
    """
    # System admin has all permissions
    if Scope.SYSTEM_ADMIN.value in user_scopes:
        return True
    
    return required_scope.value in user_scopes


def has_any_scope(user_scopes: List[str], required_scopes: List[Scope]) -> bool:
    """
    Check if user has any of the required scopes
    
    Args:
        user_scopes: List of user's scope strings
        required_scopes: List of required scopes
        
    Returns:
        True if user has any of the scopes or is admin
    """
    # System admin has all permissions
    if Scope.SYSTEM_ADMIN.value in user_scopes:
        return True
    
    required_scope_values = [scope.value for scope in required_scopes]
    return any(scope in user_scopes for scope in required_scope_values)


def has_all_scopes(user_scopes: List[str], required_scopes: List[Scope]) -> bool:
    """
    Check if user has all of the required scopes
    
    Args:
        user_scopes: List of user's scope strings
        required_scopes: List of required scopes
        
    Returns:
        True if user has all scopes or is admin
    """
    # System admin has all permissions
    if Scope.SYSTEM_ADMIN.value in user_scopes:
        return True
    
    required_scope_values = [scope.value for scope in required_scopes]
    return all(scope in user_scopes for scope in required_scope_values)