# Routers module initialization
from app.routers.auth_router import router as auth_router
from app.routers.course_router import router as course_router
from app.routers.ai_router import router as ai_router
from app.routers.learning_router import router as learning_router
from app.routers.progress_router import router as progress_router
from app.routers.assessment_router import router as assessment_router
from app.routers.tutor_router import router as tutor_router
from app.routers.coaching_router import router as coaching_router
from app.routers.research_router import router as research_router
from app.routers.collaboration_router import router as collaboration_router
from app.routers.analytics_router import router as analytics_router

__all__ = [
    "auth_router",
    "course_router",
    "ai_router",
    "learning_router",
    "progress_router",
    "assessment_router",
    "tutor_router",
    "coaching_router",
    "research_router",
    "collaboration_router",
    "analytics_router",
]
