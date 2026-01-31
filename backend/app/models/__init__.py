# Models module initialization
from app.models.user import User, UserRole
from app.models.course import Course, Chapter, Section, CourseStatus, ContentType
from app.models.enrollment import Enrollment, EnrollmentStatus
from app.models.progress import ProgressRecord, LearningGoal, AIInteraction
from app.models.assessment import Quiz, Question, QuizAttempt, QuizType, QuestionType, DifficultyLevel
from app.models.coaching import (
    CoachingGoal, GoalMilestone, GoalStatus, GoalPriority,
    MentorProfile, MentorAssignment,
    CoachingSession, SessionType, SessionStatus,
    AICoachMessage
)
from app.models.research import (
    ResearchProject, ProjectStatus,
    ResearchDocument, DocumentType,
    Citation, CitationStyle,
    ResearchDraft, LiteratureComparison
)
from app.models.collaboration import (
    CollaborationRoom, RoomType, RoomStatus,
    RoomMessage, MessageType,
    SharedDocument, DiscussionThread,
    RoomInvitation, WhiteboardSession
)
from app.models.analytics import (
    UserMetric, CourseMetric, ResearchMetric,
    InstitutionalMetric, Report, Dashboard,
    LearningStreak, MetricType, ReportType,
    ReportFormat, TimeGranularity
)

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
    # Coaching
    "CoachingGoal",
    "GoalMilestone",
    "GoalStatus",
    "GoalPriority",
    "MentorProfile",
    "MentorAssignment",
    "CoachingSession",
    "SessionType",
    "SessionStatus",
    "AICoachMessage",
    # Research
    "ResearchProject",
    "ProjectStatus",
    "ResearchDocument",
    "DocumentType",
    "Citation",
    "CitationStyle",
    "ResearchDraft",
    "LiteratureComparison",
    # Collaboration
    "CollaborationRoom",
    "RoomType",
    "RoomStatus",
    "RoomMessage",
    "MessageType",
    "SharedDocument",
    "DiscussionThread",
    "RoomInvitation",
    "WhiteboardSession",
    # Analytics
    "UserMetric",
    "CourseMetric",
    "ResearchMetric",
    "InstitutionalMetric",
    "Report",
    "Dashboard",
    "LearningStreak",
    "MetricType",
    "ReportType",
    "ReportFormat",
    "TimeGranularity",
]

