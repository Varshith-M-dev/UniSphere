"""
Collaboration Service

Provides collaboration features including:
- Virtual room management
- Real-time messaging
- Shared documents
- Discussion threads
- Group AI assistant

BRD Requirements: 8.4 Collaboration Module
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import uuid
import json

from app.models.collaboration import (
    CollaborationRoom, RoomType, RoomStatus,
    RoomMessage, MessageType,
    SharedDocument, DiscussionThread,
    RoomInvitation, WhiteboardSession
)
from app.models.user import User
from app.ai.llm_service import LLMService
from app.config import settings


class RoomService:
    """
    Virtual room management
    
    BRD: Virtual classrooms and research rooms
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_room(
        self,
        owner_id: int,
        name: str,
        room_type: RoomType = RoomType.STUDY_GROUP,
        description: Optional[str] = None,
        is_private: bool = False,
        course_id: Optional[int] = None,
        research_project_id: Optional[int] = None,
        ai_persona: Optional[str] = None
    ) -> CollaborationRoom:
        """Create a new collaboration room"""
        room = CollaborationRoom(
            owner_id=owner_id,
            name=name,
            room_type=room_type,
            description=description,
            is_private=is_private,
            course_id=course_id,
            research_project_id=research_project_id,
            ai_persona=ai_persona or "assistant",
            allow_ai_assistant=True
        )
        
        self.db.add(room)
        self.db.commit()
        self.db.refresh(room)
        
        return room
    
    def get_room(self, room_id: int, user_id: int) -> Optional[CollaborationRoom]:
        """Get a room by ID (checks access)"""
        room = self.db.query(CollaborationRoom).filter(
            CollaborationRoom.id == room_id
        ).first()
        
        if not room:
            return None
        
        # Check access for private rooms
        if room.is_private and room.owner_id != user_id:
            # TODO: Check membership table
            pass
        
        return room
    
    def get_user_rooms(
        self,
        user_id: int,
        room_type: Optional[RoomType] = None
    ) -> List[CollaborationRoom]:
        """Get all rooms a user has access to"""
        query = self.db.query(CollaborationRoom).filter(
            or_(
                CollaborationRoom.owner_id == user_id,
                CollaborationRoom.is_private == False
            ),
            CollaborationRoom.status == RoomStatus.ACTIVE
        )
        
        if room_type:
            query = query.filter(CollaborationRoom.room_type == room_type)
        
        return query.order_by(desc(CollaborationRoom.last_activity)).all()
    
    def get_public_rooms(
        self,
        room_type: Optional[RoomType] = None,
        limit: int = 20
    ) -> List[CollaborationRoom]:
        """Get public rooms"""
        query = self.db.query(CollaborationRoom).filter(
            CollaborationRoom.is_private == False,
            CollaborationRoom.status == RoomStatus.ACTIVE
        )
        
        if room_type:
            query = query.filter(CollaborationRoom.room_type == room_type)
        
        return query.order_by(desc(CollaborationRoom.last_activity)).limit(limit).all()
    
    def update_room(
        self,
        room_id: int,
        owner_id: int,
        **updates
    ) -> CollaborationRoom:
        """Update room settings"""
        room = self.db.query(CollaborationRoom).filter(
            and_(
                CollaborationRoom.id == room_id,
                CollaborationRoom.owner_id == owner_id
            )
        ).first()
        
        if not room:
            raise ValueError("Room not found or not authorized")
        
        for key, value in updates.items():
            if hasattr(room, key) and value is not None:
                setattr(room, key, value)
        
        self.db.commit()
        self.db.refresh(room)
        
        return room
    
    def archive_room(self, room_id: int, owner_id: int) -> bool:
        """Archive a room"""
        room = self.db.query(CollaborationRoom).filter(
            and_(
                CollaborationRoom.id == room_id,
                CollaborationRoom.owner_id == owner_id
            )
        ).first()
        
        if not room:
            return False
        
        room.status = RoomStatus.ARCHIVED
        self.db.commit()
        
        return True
    
    def schedule_session(
        self,
        room_id: int,
        owner_id: int,
        start_time: datetime,
        end_time: datetime
    ) -> CollaborationRoom:
        """Schedule a session for a room (office hours, etc.)"""
        room = self.db.query(CollaborationRoom).filter(
            and_(
                CollaborationRoom.id == room_id,
                CollaborationRoom.owner_id == owner_id
            )
        ).first()
        
        if not room:
            raise ValueError("Room not found")
        
        room.scheduled_start = start_time
        room.scheduled_end = end_time
        room.status = RoomStatus.SCHEDULED
        
        self.db.commit()
        self.db.refresh(room)
        
        return room


class MessagingService:
    """
    Real-time messaging service
    
    BRD: Messaging and discussion boards
    """
    
    def __init__(self, db: Session):
        self.db = db
        self._llm = None
    
    @property
    def llm(self):
        if self._llm is None:
            self._llm = LLMService()
        return self._llm
    
    def send_message(
        self,
        room_id: int,
        user_id: int,
        content: str,
        message_type: MessageType = MessageType.TEXT,
        thread_id: Optional[int] = None,
        reply_to_id: Optional[int] = None,
        file_url: Optional[str] = None,
        file_name: Optional[str] = None
    ) -> RoomMessage:
        """Send a message to a room"""
        message = RoomMessage(
            room_id=room_id,
            user_id=user_id,
            content=content,
            message_type=message_type,
            thread_id=thread_id,
            reply_to_id=reply_to_id,
            file_url=file_url,
            file_name=file_name
        )
        
        self.db.add(message)
        
        # Update room stats
        room = self.db.query(CollaborationRoom).filter(
            CollaborationRoom.id == room_id
        ).first()
        if room:
            room.message_count = (room.message_count or 0) + 1
            room.last_activity = datetime.utcnow()
        
        # Update thread reply count
        if thread_id:
            thread = self.db.query(DiscussionThread).filter(
                DiscussionThread.id == thread_id
            ).first()
            if thread:
                thread.reply_count = (thread.reply_count or 0) + 1
                thread.last_reply_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(message)
        
        return message
    
    def get_messages(
        self,
        room_id: int,
        limit: int = 50,
        before_id: Optional[int] = None,
        thread_id: Optional[int] = None
    ) -> List[RoomMessage]:
        """Get messages from a room"""
        query = self.db.query(RoomMessage).filter(
            RoomMessage.room_id == room_id
        )
        
        if thread_id:
            query = query.filter(RoomMessage.thread_id == thread_id)
        else:
            # Main chat - exclude thread replies
            query = query.filter(RoomMessage.thread_id == None)
        
        if before_id:
            query = query.filter(RoomMessage.id < before_id)
        
        return query.order_by(desc(RoomMessage.created_at)).limit(limit).all()
    
    def pin_message(self, message_id: int, user_id: int) -> RoomMessage:
        """Pin a message"""
        message = self.db.query(RoomMessage).filter(
            RoomMessage.id == message_id
        ).first()
        
        if not message:
            raise ValueError("Message not found")
        
        # Check if user is room owner
        room = self.db.query(CollaborationRoom).filter(
            CollaborationRoom.id == message.room_id
        ).first()
        
        if room.owner_id != user_id:
            raise ValueError("Not authorized to pin messages")
        
        message.is_pinned = True
        self.db.commit()
        self.db.refresh(message)
        
        return message
    
    def add_reaction(
        self,
        message_id: int,
        user_id: int,
        emoji: str
    ) -> RoomMessage:
        """Add a reaction to a message"""
        message = self.db.query(RoomMessage).filter(
            RoomMessage.id == message_id
        ).first()
        
        if not message:
            raise ValueError("Message not found")
        
        reactions = message.reactions or {}
        if emoji not in reactions:
            reactions[emoji] = []
        
        if user_id not in reactions[emoji]:
            reactions[emoji].append(user_id)
        
        message.reactions = reactions
        self.db.commit()
        self.db.refresh(message)
        
        return message
    
    async def get_ai_response(
        self,
        room_id: int,
        user_message: str,
        user_id: int
    ) -> RoomMessage:
        """
        Get AI assistant response for a room
        
        BRD: Group AI assistant
        """
        room = self.db.query(CollaborationRoom).filter(
            CollaborationRoom.id == room_id
        ).first()
        
        if not room or not room.allow_ai_assistant:
            raise ValueError("AI assistant not available")
        
        # Build context from room
        context_parts = []
        
        # Add room context
        if room.ai_context:
            context_parts.append(f"Room Context: {room.ai_context}")
        
        # Get recent messages for context
        recent_messages = self.db.query(RoomMessage).filter(
            RoomMessage.room_id == room_id,
            RoomMessage.message_type != MessageType.SYSTEM
        ).order_by(desc(RoomMessage.created_at)).limit(10).all()
        
        if recent_messages:
            chat_history = "\n".join([
                f"{'AI' if m.message_type == MessageType.AI_RESPONSE else 'User'}: {m.content[:200]}"
                for m in reversed(recent_messages)
            ])
            context_parts.append(f"Recent conversation:\n{chat_history}")
        
        # Get shared documents summaries
        shared_docs = self.db.query(SharedDocument).filter(
            SharedDocument.room_id == room_id,
            SharedDocument.ai_summary != None
        ).limit(5).all()
        
        if shared_docs:
            docs_context = "\n".join([
                f"- {d.title}: {d.ai_summary[:100]}..." if d.ai_summary else f"- {d.title}"
                for d in shared_docs
            ])
            context_parts.append(f"Shared documents:\n{docs_context}")
        
        # Build system prompt based on persona
        persona_prompts = {
            "tutor": "You are a helpful tutor assisting students in a study group. Explain concepts clearly and encourage learning.",
            "research_assistant": "You are a research assistant helping with academic research. Provide scholarly insights and help with analysis.",
            "assistant": "You are a helpful assistant for this collaboration room. Help participants with their questions and discussions."
        }
        
        system_prompt = persona_prompts.get(room.ai_persona, persona_prompts["assistant"])
        
        if context_parts:
            system_prompt += f"\n\nContext:\n" + "\n\n".join(context_parts)
        
        # Generate response
        response = await self.llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_message
        )
        
        # Save AI message
        ai_message = RoomMessage(
            room_id=room_id,
            user_id=None,  # AI message
            content=response,
            message_type=MessageType.AI_RESPONSE,
            ai_model=self.llm.model or "default",
            ai_context_used=json.dumps(context_parts[:2]) if context_parts else None
        )
        
        self.db.add(ai_message)
        
        # Update room activity
        room.last_activity = datetime.utcnow()
        room.message_count = (room.message_count or 0) + 1
        
        self.db.commit()
        self.db.refresh(ai_message)
        
        return ai_message


class DocumentSharingService:
    """
    Shared document management
    
    BRD: Shared documents and AI context
    """
    
    def __init__(self, db: Session):
        self.db = db
        self._llm = None
    
    @property
    def llm(self):
        if self._llm is None:
            self._llm = LLMService()
        return self._llm
    
    def share_document(
        self,
        room_id: int,
        user_id: int,
        title: str,
        content: Optional[str] = None,
        description: Optional[str] = None,
        file_path: Optional[str] = None,
        file_name: Optional[str] = None,
        mime_type: Optional[str] = None,
        is_editable: bool = False
    ) -> SharedDocument:
        """Share a document in a room"""
        document = SharedDocument(
            room_id=room_id,
            uploaded_by=user_id,
            title=title,
            description=description,
            content=content,
            file_path=file_path,
            file_name=file_name,
            mime_type=mime_type,
            is_editable=is_editable
        )
        
        self.db.add(document)
        
        # Update room stats
        room = self.db.query(CollaborationRoom).filter(
            CollaborationRoom.id == room_id
        ).first()
        if room:
            room.document_count = (room.document_count or 0) + 1
            room.last_activity = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(document)
        
        return document
    
    def get_room_documents(
        self,
        room_id: int,
        limit: int = 50
    ) -> List[SharedDocument]:
        """Get all documents in a room"""
        return self.db.query(SharedDocument).filter(
            SharedDocument.room_id == room_id
        ).order_by(desc(SharedDocument.uploaded_at)).limit(limit).all()
    
    async def summarize_document(
        self,
        document_id: int,
        user_id: int
    ) -> SharedDocument:
        """Generate AI summary for a document"""
        document = self.db.query(SharedDocument).filter(
            SharedDocument.id == document_id
        ).first()
        
        if not document:
            raise ValueError("Document not found")
        
        if not document.content:
            raise ValueError("Document has no content to summarize")
        
        summary = await self.llm.generate(
            system_prompt="You are a summarization expert. Provide concise, informative summaries.",
            user_prompt=f"Summarize this document in 2-3 paragraphs:\n\nTitle: {document.title}\n\nContent:\n{document.content[:5000]}"
        )
        
        document.ai_summary = summary
        document.is_indexed = True
        
        self.db.commit()
        self.db.refresh(document)
        
        return document
    
    def track_view(self, document_id: int) -> None:
        """Track document view"""
        document = self.db.query(SharedDocument).filter(
            SharedDocument.id == document_id
        ).first()
        
        if document:
            document.view_count = (document.view_count or 0) + 1
            self.db.commit()


class ThreadService:
    """
    Discussion thread management
    
    BRD: Discussion boards
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_thread(
        self,
        room_id: int,
        user_id: int,
        title: str,
        description: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> DiscussionThread:
        """Create a new discussion thread"""
        thread = DiscussionThread(
            room_id=room_id,
            created_by=user_id,
            title=title,
            description=description,
            tags=tags
        )
        
        self.db.add(thread)
        self.db.commit()
        self.db.refresh(thread)
        
        return thread
    
    def get_room_threads(
        self,
        room_id: int,
        include_locked: bool = True
    ) -> List[DiscussionThread]:
        """Get all threads in a room"""
        query = self.db.query(DiscussionThread).filter(
            DiscussionThread.room_id == room_id
        )
        
        if not include_locked:
            query = query.filter(DiscussionThread.is_locked == False)
        
        # Pinned first, then by recent activity
        return query.order_by(
            desc(DiscussionThread.is_pinned),
            desc(DiscussionThread.last_reply_at)
        ).all()
    
    def pin_thread(self, thread_id: int, user_id: int) -> DiscussionThread:
        """Pin a thread"""
        thread = self.db.query(DiscussionThread).join(CollaborationRoom).filter(
            DiscussionThread.id == thread_id,
            CollaborationRoom.owner_id == user_id
        ).first()
        
        if not thread:
            raise ValueError("Thread not found or not authorized")
        
        thread.is_pinned = True
        self.db.commit()
        self.db.refresh(thread)
        
        return thread
    
    def resolve_thread(self, thread_id: int, user_id: int) -> DiscussionThread:
        """Mark a thread as resolved"""
        thread = self.db.query(DiscussionThread).filter(
            DiscussionThread.id == thread_id,
            or_(
                DiscussionThread.created_by == user_id,
                # Or room owner
            )
        ).first()
        
        if not thread:
            raise ValueError("Thread not found or not authorized")
        
        thread.is_resolved = True
        self.db.commit()
        self.db.refresh(thread)
        
        return thread


class InvitationService:
    """
    Room invitation management
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_invitation(
        self,
        room_id: int,
        invited_by: int,
        invitee_email: str,
        message: Optional[str] = None,
        role: str = "member",
        expires_in_days: int = 7
    ) -> RoomInvitation:
        """Create an invitation to join a room"""
        # Verify inviter is room owner or moderator
        room = self.db.query(CollaborationRoom).filter(
            CollaborationRoom.id == room_id,
            CollaborationRoom.owner_id == invited_by
        ).first()
        
        if not room:
            raise ValueError("Not authorized to invite")
        
        # Generate invite code
        invite_code = str(uuid.uuid4())[:8].upper()
        
        invitation = RoomInvitation(
            room_id=room_id,
            invited_by=invited_by,
            invitee_email=invitee_email,
            invite_code=invite_code,
            message=message,
            role=role,
            expires_at=datetime.utcnow() + timedelta(days=expires_in_days)
        )
        
        self.db.add(invitation)
        self.db.commit()
        self.db.refresh(invitation)
        
        return invitation
    
    def accept_invitation(
        self,
        invite_code: str,
        user_id: int
    ) -> Tuple[RoomInvitation, CollaborationRoom]:
        """Accept a room invitation"""
        invitation = self.db.query(RoomInvitation).filter(
            RoomInvitation.invite_code == invite_code,
            RoomInvitation.is_accepted == False,
            RoomInvitation.expires_at > datetime.utcnow()
        ).first()
        
        if not invitation:
            raise ValueError("Invalid or expired invitation")
        
        invitation.is_accepted = True
        invitation.accepted_at = datetime.utcnow()
        invitation.invitee_id = user_id
        
        room = self.db.query(CollaborationRoom).filter(
            CollaborationRoom.id == invitation.room_id
        ).first()
        
        # TODO: Add user to room_members association table
        
        self.db.commit()
        self.db.refresh(invitation)
        
        return invitation, room
    
    def get_pending_invitations(
        self,
        email: str
    ) -> List[RoomInvitation]:
        """Get pending invitations for an email"""
        return self.db.query(RoomInvitation).filter(
            RoomInvitation.invitee_email == email,
            RoomInvitation.is_accepted == False,
            RoomInvitation.expires_at > datetime.utcnow()
        ).all()
