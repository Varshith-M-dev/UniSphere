"""
Enrollment model for course enrollments

Tracks student enrollments in courses with status management
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class EnrollmentStatus(str, enum.Enum):
    """Enrollment status states"""
    PENDING = "pending"       # Awaiting approval (for paid/restricted courses)
    ACTIVE = "active"         # Currently enrolled
    COMPLETED = "completed"   # Course completed
    DROPPED = "dropped"       # Student dropped the course
    EXPIRED = "expired"       # Enrollment period ended


class Enrollment(Base):
    """
    Student enrollment in a course
    
    BRD Requirement: Track student progress and engagement
    """
    __tablename__ = "enrollments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False, index=True)
    
    # Status tracking
    status = Column(Enum(EnrollmentStatus), default=EnrollmentStatus.ACTIVE, nullable=False)
    
    # Timestamps
    enrolled_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    started_at = Column(DateTime)  # When student first accessed content
    completed_at = Column(DateTime)  # When course was completed
    
    # Completion tracking
    completion_percentage = Column(Integer, default=0)  # 0-100
    last_accessed_at = Column(DateTime)
    
    # Notes
    notes = Column(Text)  # Admin/instructor notes
    
    # Relationships
    # user = relationship("User", back_populates="enrollments")
    # course = relationship("Course", back_populates="enrollments")
    progress_records = relationship("ProgressRecord", back_populates="enrollment", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Enrollment(user_id={self.user_id}, course_id={self.course_id}, status='{self.status}')>"
    
    def update_completion(self, total_sections: int, completed_sections: int):
        """Update completion percentage based on section progress"""
        if total_sections > 0:
            self.completion_percentage = int((completed_sections / total_sections) * 100)
        if self.completion_percentage >= 100:
            self.status = EnrollmentStatus.COMPLETED
            self.completed_at = datetime.utcnow()

