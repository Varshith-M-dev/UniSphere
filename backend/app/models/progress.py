"""
Progress tracking models

Tracks student learning progress at section level
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text, Boolean, Float
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class ProgressRecord(Base):
    """
    Individual section progress record
    
    BRD Requirement: Track learning progress for each student
    """
    __tablename__ = "progress_records"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    enrollment_id = Column(Integer, ForeignKey("enrollments.id"), nullable=False, index=True)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False, index=True)
    
    # Progress tracking
    progress_percentage = Column(Integer, default=0)  # 0-100
    is_completed = Column(Boolean, default=False)
    
    # Time tracking
    time_spent_seconds = Column(Integer, default=0)  # Total time spent on section
    first_accessed_at = Column(DateTime)
    last_accessed_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    # Learning metrics
    video_progress_seconds = Column(Integer, default=0)  # For video content
    scroll_depth_percentage = Column(Integer, default=0)  # For text content
    
    # User notes (personal notes while learning)
    notes = Column(Text)
    
    # Relationships
    enrollment = relationship("Enrollment", back_populates="progress_records")
    # section = relationship("Section", back_populates="progress_records")
    
    def __repr__(self):
        return f"<ProgressRecord(enrollment_id={self.enrollment_id}, section_id={self.section_id}, progress={self.progress_percentage}%)>"
    
    def mark_complete(self):
        """Mark section as completed"""
        self.is_completed = True
        self.progress_percentage = 100
        self.completed_at = datetime.utcnow()
    
    def update_access(self):
        """Update access timestamps"""
        now = datetime.utcnow()
        if not self.first_accessed_at:
            self.first_accessed_at = now
        self.last_accessed_at = now


class LearningGoal(Base):
    """
    Personal learning goals set by students
    
    BRD Requirement: Goal setting and progress tracking (Coaching module)
    """
    __tablename__ = "learning_goals"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Goal details
    title = Column(String(200), nullable=False)
    description = Column(Text)
    target_date = Column(DateTime)
    
    # Progress
    progress_percentage = Column(Integer, default=0)
    is_completed = Column(Boolean, default=False)
    
    # Related course (optional)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)
    
    def __repr__(self):
        return f"<LearningGoal(id={self.id}, title='{self.title}', progress={self.progress_percentage}%)>"


class AIInteraction(Base):
    """
    Log of AI interactions for analytics and improvement
    
    BRD Requirement: Track AI usage for transparency and improvement
    """
    __tablename__ = "ai_interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Interaction details
    interaction_type = Column(String(50), nullable=False)  # explanation, quiz_gen, summary, chat
    query = Column(Text, nullable=False)
    response = Column(Text)
    
    # Context
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=True)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=True)
    
    # Metrics
    confidence_score = Column(Float)
    hallucination_risk = Column(String(20))  # low, medium, high
    response_time_ms = Column(Integer)
    tokens_used = Column(Integer)
    
    # User feedback
    was_helpful = Column(Boolean)  # User rating
    feedback_text = Column(Text)   # User feedback
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<AIInteraction(id={self.id}, type='{self.interaction_type}', confidence={self.confidence_score})>"

