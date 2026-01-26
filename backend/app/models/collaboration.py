"""
Collaboration Module Models

Supports virtual collaboration with:
- Virtual rooms (classrooms, research rooms)
- Real-time messaging
- Shared documents
- Discussion threads
- Group AI assistant

BRD Requirements: 8.4 Collaboration Module
"""

from sqlalchemy import (
    Column, Integer, String, ForeignKey, DateTime, 
    Text, Boolean, Enum, JSON, Table
)
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


# Association table for room members
room_members = Table(
    'room_members',
    Base.metadata,
    Column('room_id', Integer, ForeignKey('collaboration_rooms.id'), primary_key=True),
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('joined_at', DateTime, default=datetime.utcnow),
    Column('role', String(50), default='member')  # owner, moderator, member
)


class RoomType(str, enum.Enum):
    """Type of collaboration room"""
    CLASSROOM = "classroom"       # Virtual classroom for courses
    RESEARCH = "research"         # Research collaboration room
    STUDY_GROUP = "study_group"   # Student study groups
    OFFICE_HOURS = "office_hours" # Lecturer office hours
    PROJECT = "project"           # Project collaboration


class RoomStatus(str, enum.Enum):
    """Status of a room"""
    ACTIVE = "active"
    ARCHIVED = "archived"
    SCHEDULED = "scheduled"


class MessageType(str, enum.Enum):
    """Type of message"""
    TEXT = "text"
    FILE = "file"
    AI_RESPONSE = "ai_response"
    SYSTEM = "system"
    ANNOUNCEMENT = "announcement"


class CollaborationRoom(Base):
    """
    Virtual collaboration room
    
    BRD: Virtual classrooms and research rooms
    """
    __tablename__ = "collaboration_rooms"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Room info
    name = Column(String(200), nullable=False)
    description = Column(Text)
    room_type = Column(Enum(RoomType), default=RoomType.STUDY_GROUP)
    status = Column(Enum(RoomStatus), default=RoomStatus.ACTIVE)
    
    # Owner/creator
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Related entities
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=True)
    research_project_id = Column(Integer, ForeignKey("research_projects.id"), nullable=True)
    
    # Settings
    is_private = Column(Boolean, default=False)
    max_members = Column(Integer, default=50)
    allow_ai_assistant = Column(Boolean, default=True)
    
    # Scheduled session (for office hours, etc.)
    scheduled_start = Column(DateTime)
    scheduled_end = Column(DateTime)
    
    # AI context
    ai_context = Column(Text)  # Context for AI assistant
    ai_persona = Column(String(100))  # "tutor", "research_assistant", etc.
    
    # Stats
    message_count = Column(Integer, default=0)
    document_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    messages = relationship("RoomMessage", back_populates="room", cascade="all, delete-orphan")
    shared_documents = relationship("SharedDocument", back_populates="room", cascade="all, delete-orphan")
    threads = relationship("DiscussionThread", back_populates="room", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<CollaborationRoom(id={self.id}, name='{self.name}', type='{self.room_type}')>"


class RoomMessage(Base):
    """
    Message in a collaboration room
    
    BRD: Messaging and discussion boards
    """
    __tablename__ = "room_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("collaboration_rooms.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Null for system/AI messages
    
    # Message content
    content = Column(Text, nullable=False)
    message_type = Column(Enum(MessageType), default=MessageType.TEXT)
    
    # Thread reference (for replies)
    thread_id = Column(Integer, ForeignKey("discussion_threads.id"), nullable=True)
    reply_to_id = Column(Integer, ForeignKey("room_messages.id"), nullable=True)
    
    # File attachment
    file_url = Column(String(1000))
    file_name = Column(String(500))
    file_type = Column(String(100))
    
    # AI-specific
    ai_model = Column(String(100))  # If AI response
    ai_context_used = Column(Text)  # Context that was used
    
    # Metadata
    is_pinned = Column(Boolean, default=False)
    is_edited = Column(Boolean, default=False)
    edited_at = Column(DateTime)
    
    # Reactions (stored as JSON)
    reactions = Column(JSON)  # {"👍": [user_ids], "❤️": [user_ids]}
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    room = relationship("CollaborationRoom", back_populates="messages")
    replies = relationship("RoomMessage", backref="parent", remote_side=[id])
    
    def __repr__(self):
        return f"<RoomMessage(id={self.id}, room_id={self.room_id}, type='{self.message_type}')>"


class SharedDocument(Base):
    """
    Document shared in a collaboration room
    
    BRD: Shared documents and AI context
    """
    __tablename__ = "shared_documents"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("collaboration_rooms.id"), nullable=False, index=True)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Document info
    title = Column(String(500), nullable=False)
    description = Column(Text)
    file_name = Column(String(500))
    file_path = Column(String(1000))
    file_size = Column(Integer)
    mime_type = Column(String(100))
    
    # Content (for text documents)
    content = Column(Text)
    
    # Collaboration features
    is_editable = Column(Boolean, default=False)  # Can others edit?
    version = Column(Integer, default=1)
    
    # AI processing
    ai_summary = Column(Text)
    is_indexed = Column(Boolean, default=False)  # Indexed for AI context
    
    # Access tracking
    view_count = Column(Integer, default=0)
    download_count = Column(Integer, default=0)
    
    # Timestamps
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    room = relationship("CollaborationRoom", back_populates="shared_documents")
    
    def __repr__(self):
        return f"<SharedDocument(id={self.id}, title='{self.title}')>"


class DiscussionThread(Base):
    """
    Discussion thread in a room
    
    BRD: Discussion boards
    """
    __tablename__ = "discussion_threads"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("collaboration_rooms.id"), nullable=False, index=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Thread info
    title = Column(String(300), nullable=False)
    description = Column(Text)
    
    # Categorization
    tags = Column(JSON)  # ["question", "discussion", "resource"]
    
    # Status
    is_pinned = Column(Boolean, default=False)
    is_locked = Column(Boolean, default=False)
    is_resolved = Column(Boolean, default=False)  # For Q&A threads
    
    # Stats
    reply_count = Column(Integer, default=0)
    view_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_reply_at = Column(DateTime)
    
    # Relationships
    room = relationship("CollaborationRoom", back_populates="threads")
    messages = relationship("RoomMessage", backref="thread")
    
    def __repr__(self):
        return f"<DiscussionThread(id={self.id}, title='{self.title}')>"


class RoomInvitation(Base):
    """
    Invitation to join a room
    """
    __tablename__ = "room_invitations"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("collaboration_rooms.id"), nullable=False)
    invited_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    invitee_email = Column(String(255), nullable=False)
    invitee_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # If user exists
    
    # Invitation details
    invite_code = Column(String(100), unique=True)
    message = Column(Text)
    role = Column(String(50), default="member")
    
    # Status
    is_accepted = Column(Boolean, default=False)
    accepted_at = Column(DateTime)
    expires_at = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<RoomInvitation(id={self.id}, room_id={self.room_id}, email='{self.invitee_email}')>"


class WhiteboardSession(Base):
    """
    Whiteboard session for visual collaboration
    """
    __tablename__ = "whiteboard_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("collaboration_rooms.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Whiteboard info
    title = Column(String(200))
    
    # Canvas data (JSON representation of whiteboard state)
    canvas_data = Column(JSON)
    
    # Thumbnail for preview
    thumbnail_url = Column(String(1000))
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<WhiteboardSession(id={self.id}, room_id={self.room_id})>"
