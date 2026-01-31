# Middleware module initialization
from app.middleware.rbac import (
    require_role,
    require_student,
    require_lecturer,
    require_researcher,
    require_admin,
    require_lecturer_or_admin,
    require_any_academic,
    require_verified,
)

__all__ = [
    "require_role",
    "require_student",
    "require_lecturer",
    "require_researcher",
    "require_admin",
    "require_lecturer_or_admin",
    "require_any_academic",
    "require_verified",
]
