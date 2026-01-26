from sqlalchemy import Column, Integer, String, Text, Enum, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class CourseStatus(str, enum.Enum):
    """Course publication status"""
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Course(Base):
    """Enhanced Course model with hierarchical structure for TOC-based learning"""
    __tablename__ = "courses"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    instructor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(Enum(CourseStatus), default=CourseStatus.DRAFT, nullable=False)
    
    # Metadata
    category = Column(String(100))
    level = Column(String(50))  # Beginner, Intermediate, Advanced
    estimated_duration = Column(Integer)  # in minutes
    thumbnail_url = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = Column(DateTime)
    
    # Relationships
    chapters = relationship("Chapter", back_populates="course", cascade="all, delete-orphan", 
                          order_by="Chapter.order")
    # instructor = relationship("User")
    # enrollments = relationship("Enrollment", back_populates="course")
    
    def __repr__(self):
        return f"<Course(id={self.id}, title='{self.title}', status='{self.status}')>"


class Chapter(Base):
    """Chapter model supporting hierarchical TOC structure"""
    __tablename__ = "chapters"
    
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    order = Column(Integer, default=0, nullable=False)
    
    # Hierarchical support (for nested chapters)
    parent_chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    course = relationship("Course", back_populates="chapters")
    sections = relationship("Section", back_populates="chapter", cascade="all, delete-orphan",
                          order_by="Section.order")
    parent = relationship("Chapter", remote_side=[id], backref="sub_chapters")
    
    def __repr__(self):
        return f"<Chapter(id={self.id}, title='{self.title}', order={self.order})>"


class ContentType(str, enum.Enum):
    """Section content types"""
    TEXT = "text"
    VIDEO = "video"
    QUIZ = "quiz"
    DOCUMENT = "document"
    ASSIGNMENT = "assignment"


class Section(Base):
    """Section model for individual learning units within chapters"""
    __tablename__ = "sections"
    
    id = Column(Integer, primary_key=True, index=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=False)
    title = Column(String(200), nullable=False)
    content_type = Column(Enum(ContentType), default=ContentType.TEXT, nullable=False)
    order = Column(Integer, default=0, nullable=False)
    
    # Content
    content_text = Column(Text)  # For TEXT type (HTML/Markdown)
    content_url = Column(String(500))  # For VIDEO, DOCUMENT (S3 URL)
    
    # AI-generated metadata
    ai_summary = Column(Text)  # AI-generated summary for quick reference
    estimated_duration = Column(Integer)  # in minutes
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    chapter = relationship("Chapter", back_populates="sections")
    # progress_records = relationship("SectionProgress", back_populates="section")
    
    def __repr__(self):
        return f"<Section(id={self.id}, title='{self.title}', type='{self.content_type}')>"
