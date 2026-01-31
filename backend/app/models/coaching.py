"""
Coaching & Mentoring Models

Supports the coaching module with:
- Learning goals and milestones
- Coaching sessions (AI and human)
- Mentor assignments
- Feedback and progress tracking

BRD Requirements: 8.2 Coaching & Mentoring Module
"""

from sqlalchemy import (
    Column, Integer, String, ForeignKey, DateTime, 
    Text, Boolean, Enum, Float, JSON
)
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class GoalStatus(str, enum.Enum):
    """Status of a learning goal"""
    DRAFT = "draft"           # Not yet started
    ACTIVE = "active"         # Currently working on
    COMPLETED = "completed"   # Successfully achieved
    PAUSED = "paused"         # Temporarily on hold
    ABANDONED = "abandoned"   # No longer pursuing


class GoalPriority(str, enum.Enum):
    """Priority level for goals"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SessionType(str, enum.Enum):
    """Type of coaching session"""
    AI_CHAT = "ai_chat"           # AI coaching conversation
    VIDEO_CALL = "video_call"     # Live video with mentor
    AUDIO_CALL = "audio_call"     # Voice call with mentor
    TEXT_CHAT = "text_chat"       # Text chat with mentor
    IN_PERSON = "in_person"       # Face-to-face meeting
    REVIEW = "review"             # Asynchronous review/feedback


class SessionStatus(str, enum.Enum):
    """Status of a coaching session"""
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class CoachingGoal(Base):
    """
    Learning goal set by student with coach support
    
    BRD: Goal setting and progress tracking
    """
    __tablename__ = "coaching_goals"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Goal details
    title = Column(String(200), nullable=False)
    description = Column(Text)
    category = Column(String(100))  # e.g., "Course Completion", "Skill Development", "Research"
    
    # Status and priority
    status = Column(Enum(GoalStatus), default=GoalStatus.DRAFT, nullable=False)
    priority = Column(Enum(GoalPriority), default=GoalPriority.MEDIUM)
    
    # Timeline
    target_date = Column(DateTime)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    # Progress tracking
    progress_percentage = Column(Integer, default=0)  # 0-100
    
    # Related course (optional)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=True)
    
    # AI-generated insights
    ai_recommendations = Column(Text)  # AI suggestions for achieving goal
    ai_risk_assessment = Column(String(50))  # low, medium, high risk of not achieving
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    milestones = relationship("GoalMilestone", back_populates="goal", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<CoachingGoal(id={self.id}, title='{self.title}', status='{self.status}')>"


class GoalMilestone(Base):
    """
    Milestone/checkpoint within a goal
    
    Breaks down goals into achievable steps
    """
    __tablename__ = "goal_milestones"
    
    id = Column(Integer, primary_key=True, index=True)
    goal_id = Column(Integer, ForeignKey("coaching_goals.id"), nullable=False, index=True)
    
    # Milestone details
    title = Column(String(200), nullable=False)
    description = Column(Text)
    order = Column(Integer, default=1)
    
    # Completion
    is_completed = Column(Boolean, default=False)
    completed_at = Column(DateTime)
    
    # Target date
    target_date = Column(DateTime)
    
    # Evidence/proof of completion
    evidence_notes = Column(Text)
    evidence_url = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    goal = relationship("CoachingGoal", back_populates="milestones")
    
    def __repr__(self):
        return f"<GoalMilestone(id={self.id}, title='{self.title}', completed={self.is_completed})>"


class MentorProfile(Base):
    """
    Mentor/Coach profile for human mentoring
    
    BRD: Human mentoring scheduling
    """
    __tablename__ = "mentor_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True, index=True)
    
    # Professional info
    title = Column(String(100))  # e.g., "Professor", "Industry Expert"
    bio = Column(Text)
    expertise_areas = Column(JSON)  # ["AI", "Machine Learning", "Data Science"]
    
    # Availability
    is_available = Column(Boolean, default=True)
    max_mentees = Column(Integer, default=10)
    current_mentees = Column(Integer, default=0)
    
    # Scheduling
    availability_schedule = Column(JSON)  # Weekly schedule
    timezone = Column(String(50), default="UTC")
    session_duration_minutes = Column(Integer, default=30)
    
    # Ratings
    average_rating = Column(Float, default=0.0)
    total_sessions = Column(Integer, default=0)
    total_reviews = Column(Integer, default=0)
    
    # Contact preferences
    preferred_session_types = Column(JSON)  # ["video_call", "text_chat"]
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    assignments = relationship("MentorAssignment", back_populates="mentor")
    sessions = relationship("CoachingSession", back_populates="mentor")
    
    def __repr__(self):
        return f"<MentorProfile(id={self.id}, user_id={self.user_id}, rating={self.average_rating})>"


class MentorAssignment(Base):
    """
    Assignment of mentor to mentee (student)
    """
    __tablename__ = "mentor_assignments"
    
    id = Column(Integer, primary_key=True, index=True)
    mentor_id = Column(Integer, ForeignKey("mentor_profiles.id"), nullable=False, index=True)
    mentee_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Assignment details
    focus_area = Column(String(200))  # What the mentoring focuses on
    notes = Column(Text)
    
    # Status
    is_active = Column(Boolean, default=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime)
    
    # Related course (optional)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    mentor = relationship("MentorProfile", back_populates="assignments")
    
    def __repr__(self):
        return f"<MentorAssignment(mentor_id={self.mentor_id}, mentee_id={self.mentee_id})>"


class CoachingSession(Base):
    """
    Coaching session (AI or human)
    
    BRD: AI coaching assistant, Human mentoring scheduling
    """
    __tablename__ = "coaching_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Participants
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    mentor_id = Column(Integer, ForeignKey("mentor_profiles.id"), nullable=True, index=True)  # Null for AI sessions
    
    # Session details
    session_type = Column(Enum(SessionType), nullable=False)
    status = Column(Enum(SessionStatus), default=SessionStatus.SCHEDULED)
    title = Column(String(200))
    agenda = Column(Text)
    
    # Scheduling
    scheduled_at = Column(DateTime)
    started_at = Column(DateTime)
    ended_at = Column(DateTime)
    duration_minutes = Column(Integer)
    
    # For video/audio calls
    meeting_url = Column(String(500))
    
    # Session content
    notes = Column(Text)  # Session notes/transcript
    summary = Column(Text)  # AI-generated summary
    action_items = Column(JSON)  # List of action items
    
    # Feedback
    student_rating = Column(Integer)  # 1-5
    student_feedback = Column(Text)
    mentor_notes = Column(Text)  # Private mentor notes
    
    # AI session specific
    ai_conversation = Column(JSON)  # Full conversation history for AI sessions
    
    # Related goal
    goal_id = Column(Integer, ForeignKey("coaching_goals.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    mentor = relationship("MentorProfile", back_populates="sessions")
    
    def __repr__(self):
        return f"<CoachingSession(id={self.id}, type='{self.session_type}', status='{self.status}')>"


class AICoachMessage(Base):
    """
    Individual message in AI coaching conversation
    
    Stored separately for efficient retrieval and analysis
    """
    __tablename__ = "ai_coach_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("coaching_sessions.id"), nullable=False, index=True)
    
    # Message content
    role = Column(String(20), nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    
    # Context
    context_type = Column(String(50))  # "goal", "course", "general"
    context_id = Column(Integer)  # ID of related goal/course
    
    # AI metadata
    model_used = Column(String(100))
    tokens_used = Column(Integer)
    response_time_ms = Column(Integer)
    
    # Feedback
    was_helpful = Column(Boolean)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<AICoachMessage(id={self.id}, role='{self.role}')>"
