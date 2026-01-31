# Auth module initialization
from app.auth.auth_service import (
    fastapi_users,
    current_active_user,
    current_verified_user,
    current_superuser,
    auth_backend,
)

__all__ = [
    "fastapi_users",
    "current_active_user",
    "current_verified_user",
    "current_superuser",
    "auth_backend",
]
