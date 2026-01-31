"""
RBAC Middleware for role-based access control

Decorators and dependencies for protecting routes by user role
"""

from functools import wraps
from typing import List
from fastapi import HTTPException, status, Depends

from app.models.user import User, UserRole
from app.auth.auth_service import current_active_user


def require_role(*allowed_roles: UserRole):
    """
    Decorator/dependency to enforce role-based access control
    
    Usage:
        @router.get("/admin/users")
        async def get_users(
            current_user: User = Depends(require_role(UserRole.ADMIN))
        ):
            return {"users": [...]}
    
    Args:
        *allowed_roles: One or more UserRole enum values
        
    Returns:
        FastAPI dependency function
    """
    async def role_checker(current_user: User = Depends(current_active_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[r.value for r in allowed_roles]}"
            )
        return current_user
    
    return role_checker


# Specific role dependencies for convenience
require_student = require_role(UserRole.STUDENT)
require_lecturer = require_role(UserRole.LECTURER)
require_researcher = require_role(UserRole.RESEARCHER)
require_admin = require_role(UserRole.ADMIN)

# Multiple role support
require_lecturer_or_admin = require_role(UserRole.LECTURER, UserRole.ADMIN)
require_any_academic = require_role(UserRole.STUDENT, UserRole.LECTURER, UserRole.RESEARCHER)


def require_permissions(*permissions: str):
    """
    Fine-grained permission checking (for future expansion)
    
    Args:
        *permissions: Permission strings (e.g., "course.create", "assignment.grade")
        
    Returns:
        FastAPI dependency
    """
    async def permission_checker(current_user: User = Depends(current_active_user)):
        # TODO: Implement permission table and checking
        # For now, just check if user is active
        if not current_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        return current_user
    
    return permission_checker


def require_verified(current_user: User = Depends(current_active_user)):
    """
    Require user to have verified email
    
    Usage:
        @router.post("/sensitive-action")
        async def sensitive_action(
            current_user: User = Depends(require_verified)
        ):
            ...
    """
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email verification required for this action"
        )
    return current_user
