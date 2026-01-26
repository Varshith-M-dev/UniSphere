# Models module initialization
from app.models.user import User, UserRole
from app.models.course import Course, Chapter, Section, CourseStatus, ContentType
from app.models.enrollment import Enrollment, EnrollmentStatus
from app.models.progress import ProgressRecord, LearningGoal, AIInteraction
from app.models.assessment import Quiz, Question, QuizAttempt, QuizType, QuestionType, DifficultyLevel

__all__ = [
    # User
    "User",
    "UserRole",
    # Course
    "Course",
    "Chapter",
    "Section",
    "CourseStatus",
    "ContentType",
    # Enrollment
    "Enrollment",
    "EnrollmentStatus",
    # Progress
    "ProgressRecord",
    "LearningGoal",
    "AIInteraction",
    # Assessment
    "Quiz",
    "Question",
    "QuizAttempt",
    "QuizType",
    "QuestionType",
    "DifficultyLevel",
]

