from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class UserRole(str, enum.Enum):
    """User role enumeration for RBAC"""
    STUDENT = "student"
    LECTURER = "lecturer"
    RESEARCHER = "researcher"
    ADMIN = "admin"


class User(Base):
    """Enhanced User model with authentication and profile fields"""
    __tablename__ = "users"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Authentication fields
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_superuser = Column(Boolean, default=False)
    
    # Profile fields
    first_name = Column(String(100))
    last_name = Column(String(100))
    bio = Column(Text)
    avatar_url = Column(String(500))
    
    # Role and institution (for multi-tenant future)
    role = Column(Enum(UserRole), default=UserRole.STUDENT, nullable=False)
    institution_id = Column(String(100), index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships (will be populated as we add more models)
    # enrollments = relationship("Enrollment", back_populates="student")
    # coaching_goals = relationship("CoachingGoal", back_populates="student")
    # research_papers = relationship("ResearchPaper", back_populates="researcher")
    
    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"
    
    @property
    def full_name(self):
        """Return full name if available"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.email.split('@')[0]
