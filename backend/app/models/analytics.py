"""
Analytics & Reporting Module Models

Supports analytics and reporting with:
- Learning progress tracking
- Research productivity metrics
- Engagement analytics
- Institutional reports

BRD Requirements: 8.6 Analytics & Reporting
"""

from sqlalchemy import (
    Column, Integer, String, ForeignKey, DateTime, 
    Text, Boolean, Enum, Float, JSON, Date
)
from sqlalchemy.orm import relationship
from datetime import datetime, date
import enum

from app.database import Base


class MetricType(str, enum.Enum):
    """Type of metric being tracked"""
    LEARNING = "learning"
    RESEARCH = "research"
    COACHING = "coaching"
    COLLABORATION = "collaboration"
    ENGAGEMENT = "engagement"


class ReportType(str, enum.Enum):
    """Type of report"""
    STUDENT_PROGRESS = "student_progress"
    COURSE_ANALYTICS = "course_analytics"
    RESEARCH_PRODUCTIVITY = "research_productivity"
    ENGAGEMENT_SUMMARY = "engagement_summary"
    INSTITUTIONAL = "institutional"
    CUSTOM = "custom"


class ReportFormat(str, enum.Enum):
    """Export format for reports"""
    PDF = "pdf"
    CSV = "csv"
    EXCEL = "excel"
    JSON = "json"


class TimeGranularity(str, enum.Enum):
    """Time granularity for metrics"""
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"


class UserMetric(Base):
    """
    Individual user metrics snapshot
    
    BRD: Learning progress dashboards
    """
    __tablename__ = "user_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    metric_date = Column(Date, nullable=False, index=True)
    metric_type = Column(Enum(MetricType), nullable=False)
    
    # Learning metrics
    courses_enrolled = Column(Integer, default=0)
    courses_completed = Column(Integer, default=0)
    sections_completed = Column(Integer, default=0)
    study_time_minutes = Column(Integer, default=0)
    quiz_attempts = Column(Integer, default=0)
    quiz_avg_score = Column(Float)
    
    # Engagement metrics
    login_count = Column(Integer, default=0)
    ai_interactions = Column(Integer, default=0)
    messages_sent = Column(Integer, default=0)
    documents_viewed = Column(Integer, default=0)
    
    # Research metrics
    research_projects = Column(Integer, default=0)
    documents_uploaded = Column(Integer, default=0)
    citations_added = Column(Integer, default=0)
    
    # Coaching metrics
    coaching_sessions = Column(Integer, default=0)
    goals_created = Column(Integer, default=0)
    goals_completed = Column(Integer, default=0)
    
    # Computed scores
    engagement_score = Column(Float)  # 0-100
    progress_score = Column(Float)    # 0-100
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<UserMetric(user_id={self.user_id}, date={self.metric_date}, type={self.metric_type})>"


class CourseMetric(Base):
    """
    Course-level analytics
    
    BRD: Learning outcome metrics
    """
    __tablename__ = "course_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False, index=True)
    metric_date = Column(Date, nullable=False, index=True)
    
    # Enrollment metrics
    total_enrollments = Column(Integer, default=0)
    active_learners = Column(Integer, default=0)
    new_enrollments = Column(Integer, default=0)
    completions = Column(Integer, default=0)
    
    # Progress metrics
    avg_completion_rate = Column(Float)  # 0-100%
    avg_time_to_complete = Column(Integer)  # Minutes
    
    # Assessment metrics
    quiz_attempts = Column(Integer, default=0)
    avg_quiz_score = Column(Float)
    pass_rate = Column(Float)  # Percentage passing
    
    # Engagement metrics
    total_study_time = Column(Integer, default=0)  # Minutes
    ai_questions_asked = Column(Integer, default=0)
    discussion_posts = Column(Integer, default=0)
    
    # Content metrics
    most_viewed_sections = Column(JSON)  # [{section_id, views}]
    most_difficult_sections = Column(JSON)  # Based on quiz performance
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<CourseMetric(course_id={self.course_id}, date={self.metric_date})>"


class ResearchMetric(Base):
    """
    Research productivity metrics
    
    BRD: Research productivity metrics
    """
    __tablename__ = "research_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    metric_date = Column(Date, nullable=False, index=True)
    
    # Project metrics
    active_projects = Column(Integer, default=0)
    projects_completed = Column(Integer, default=0)
    
    # Document metrics
    documents_analyzed = Column(Integer, default=0)
    literature_reviews_generated = Column(Integer, default=0)
    
    # Writing metrics
    drafts_created = Column(Integer, default=0)
    total_words_written = Column(Integer, default=0)
    
    # Citation metrics
    citations_managed = Column(Integer, default=0)
    bibliographies_generated = Column(Integer, default=0)
    
    # Collaboration metrics
    collaborators = Column(Integer, default=0)
    shared_documents = Column(Integer, default=0)
    
    # AI usage
    ai_summaries_requested = Column(Integer, default=0)
    ai_comparisons_requested = Column(Integer, default=0)
    
    # Productivity score
    productivity_score = Column(Float)  # 0-100
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<ResearchMetric(user_id={self.user_id}, date={self.metric_date})>"


class InstitutionalMetric(Base):
    """
    Institution-wide metrics
    
    BRD: Institutional reports
    """
    __tablename__ = "institutional_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    metric_date = Column(Date, nullable=False, index=True)
    granularity = Column(Enum(TimeGranularity), default=TimeGranularity.DAILY)
    
    # User metrics
    total_users = Column(Integer, default=0)
    active_users = Column(Integer, default=0)
    new_registrations = Column(Integer, default=0)
    
    # Role breakdown
    student_count = Column(Integer, default=0)
    lecturer_count = Column(Integer, default=0)
    researcher_count = Column(Integer, default=0)
    admin_count = Column(Integer, default=0)
    
    # Learning metrics
    total_courses = Column(Integer, default=0)
    active_courses = Column(Integer, default=0)
    total_enrollments = Column(Integer, default=0)
    course_completions = Column(Integer, default=0)
    
    # Research metrics
    total_research_projects = Column(Integer, default=0)
    active_research_projects = Column(Integer, default=0)
    
    # Collaboration metrics
    active_rooms = Column(Integer, default=0)
    total_messages = Column(Integer, default=0)
    
    # AI usage
    total_ai_interactions = Column(Integer, default=0)
    ai_tutor_queries = Column(Integer, default=0)
    ai_coach_sessions = Column(Integer, default=0)
    
    # Engagement
    avg_session_duration = Column(Integer)  # Minutes
    avg_daily_logins = Column(Float)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<InstitutionalMetric(date={self.metric_date}, granularity={self.granularity})>"


class Report(Base):
    """
    Generated report record
    
    BRD: Export reports (PDF/CSV)
    """
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    generated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Report info
    title = Column(String(300), nullable=False)
    report_type = Column(Enum(ReportType), nullable=False)
    description = Column(Text)
    
    # Parameters used
    parameters = Column(JSON)  # {date_range, filters, etc.}
    
    # Output
    format = Column(Enum(ReportFormat), default=ReportFormat.PDF)
    file_path = Column(String(1000))
    file_size = Column(Integer)
    
    # Data snapshot (for quick access)
    summary_data = Column(JSON)
    
    # Scheduling
    is_scheduled = Column(Boolean, default=False)
    schedule_cron = Column(String(100))  # Cron expression
    next_run = Column(DateTime)
    
    # Status
    is_ready = Column(Boolean, default=False)
    error_message = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime)
    
    def __repr__(self):
        return f"<Report(id={self.id}, title='{self.title}', type={self.report_type})>"


class Dashboard(Base):
    """
    Custom dashboard configuration
    """
    __tablename__ = "dashboards"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Dashboard info
    name = Column(String(200), nullable=False)
    description = Column(Text)
    is_default = Column(Boolean, default=False)
    
    # Layout configuration
    layout = Column(JSON)  # Widget positions and sizes
    
    # Widgets
    widgets = Column(JSON)  # List of widget configs
    
    # Sharing
    is_public = Column(Boolean, default=False)
    shared_with = Column(JSON)  # List of user IDs
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Dashboard(id={self.id}, name='{self.name}')>"


class LearningStreak(Base):
    """
    Track user learning streaks
    """
    __tablename__ = "learning_streaks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Current streak
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    
    # Last activity
    last_activity_date = Column(Date)
    
    # History
    streak_history = Column(JSON)  # [{start, end, length}]
    
    # Timestamps
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<LearningStreak(user_id={self.user_id}, current={self.current_streak})>"
