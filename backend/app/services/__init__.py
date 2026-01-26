# Services module initialization
from app.services.progress_service import ProgressService
from app.services.quiz_service import QuizService
from app.services.recommendation_service import RecommendationService
from app.services.coaching_service import AICoachService, GoalService
from app.services.scheduling_service import SchedulingService
from app.services.research_service import (
    ResearchService, DocumentService,
    LiteratureService, CitationService
)

__all__ = [
    "ProgressService",
    "QuizService",
    "RecommendationService",
    "AICoachService",
    "GoalService",
    "SchedulingService",
    "ResearchService",
    "DocumentService",
    "LiteratureService",
    "CitationService",
]
