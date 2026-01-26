"""
Authentication API Router

Provides endpoints for user registration, login, and profile management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi_users import schemas
from pydantic import BaseModel, EmailStr
from typing import Optional

from app.models.user import User, UserRole
from app.auth.auth_service import fastapi_users, current_active_user, auth_backend

router = APIRouter()

# Pydantic schemas for requests/responses
class UserRead(schemas.BaseUser[int]):
    """User response schema"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: UserRole
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    institution_id: Optional[str] = None


class UserCreate(schemas.BaseUserCreate):
    """User registration schema"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: UserRole = UserRole.STUDENT
    institution_id: Optional[str] = None


class UserUpdate(schemas.BaseUserUpdate):
    """User profile update schema"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None


# Include FastAPI Users routes
router.include_router(
    fastapi_users.get_auth_router(auth_backend),
    prefix="/auth/jwt",
    tags=["auth"],
)

router.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate),
    prefix="/auth",
    tags=["auth"],
)

router.include_router(
    fastapi_users.get_reset_password_router(),
    prefix="/auth",
    tags=["auth"],
)

router.include_router(
    fastapi_users.get_verify_router(UserRead),
    prefix="/auth",
    tags=["auth"],
)

router.include_router(
    fastapi_users.get_users_router(UserRead, UserUpdate),
    prefix="/users",
    tags=["users"],
)


# Custom endpoints
@router.get("/auth/me", response_model=UserRead, tags=["auth"])
async def get_current_user(user: User = Depends(current_active_user)):
    """Get current authenticated user profile"""
    return user


@router.get("/users/role/{role}", tags=["users"])
async def get_users_by_role(
    role: UserRole,
    current_user: User = Depends(current_active_user)
):
    """Get users by role (admin only)"""
    # TODO: Add admin check
    # TODO: Query database for users with specified role
    return {"message": f"Endpoint to fetch {role} users"}
