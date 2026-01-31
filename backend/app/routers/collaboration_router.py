"""
Collaboration API Router

Provides endpoints for:
- Virtual room management
- Real-time messaging
- Shared documents
- Discussion threads
- Room invitations

BRD Requirements: 8.4 Collaboration Module
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel, EmailStr
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.collaboration import (
    CollaborationRoom, RoomType, RoomStatus,
    RoomMessage, MessageType,
    SharedDocument, DiscussionThread
)
from app.auth.auth_service import current_active_user
from app.services.collaboration_service import (
    RoomService, MessagingService,
    DocumentSharingService, ThreadService,
    InvitationService
)


router = APIRouter(prefix="/collaboration", tags=["Collaboration"])


# ==================== Schemas ====================

class RoomCreate(BaseModel):
    name: str
    description: Optional[str] = None
    room_type: RoomType = RoomType.STUDY_GROUP
    is_private: bool = False
    course_id: Optional[int] = None
    research_project_id: Optional[int] = None
    ai_persona: Optional[str] = None


class RoomUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_private: Optional[bool] = None
    ai_context: Optional[str] = None
    ai_persona: Optional[str] = None
    max_members: Optional[int] = None


class ScheduleSession(BaseModel):
    start_time: datetime
    end_time: datetime


class MessageCreate(BaseModel):
    content: str
    message_type: MessageType = MessageType.TEXT
    thread_id: Optional[int] = None
    reply_to_id: Optional[int] = None
    file_url: Optional[str] = None
    file_name: Optional[str] = None


class AIMessageRequest(BaseModel):
    message: str


class ReactionAdd(BaseModel):
    emoji: str


class DocumentShare(BaseModel):
    title: str
    content: Optional[str] = None
    description: Optional[str] = None
    file_path: Optional[str] = None
    file_name: Optional[str] = None
    mime_type: Optional[str] = None
    is_editable: bool = False


class ThreadCreate(BaseModel):
    title: str
    description: Optional[str] = None
    tags: Optional[List[str]] = None


class InvitationCreate(BaseModel):
    email: EmailStr
    message: Optional[str] = None
    role: str = "member"


class InvitationAccept(BaseModel):
    invite_code: str


# ==================== Room Endpoints ====================

@router.post("/rooms")
async def create_room(
    room_data: RoomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Create a new collaboration room
    """
    service = RoomService(db)
    
    room = service.create_room(
        owner_id=current_user.id,
        name=room_data.name,
        room_type=room_data.room_type,
        description=room_data.description,
        is_private=room_data.is_private,
        course_id=room_data.course_id,
        research_project_id=room_data.research_project_id,
        ai_persona=room_data.ai_persona
    )
    
    return {
        "id": room.id,
        "name": room.name,
        "room_type": room.room_type,
        "is_private": room.is_private,
        "created_at": room.created_at
    }


@router.get("/rooms")
async def get_rooms(
    room_type: Optional[RoomType] = None,
    public_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get rooms accessible to the current user
    """
    service = RoomService(db)
    
    if public_only:
        rooms = service.get_public_rooms(room_type=room_type)
    else:
        rooms = service.get_user_rooms(current_user.id, room_type=room_type)
    
    return [
        {
            "id": r.id,
            "name": r.name,
            "description": r.description,
            "room_type": r.room_type,
            "status": r.status,
            "is_private": r.is_private,
            "owner_id": r.owner_id,
            "message_count": r.message_count,
            "document_count": r.document_count,
            "allow_ai_assistant": r.allow_ai_assistant,
            "last_activity": r.last_activity,
            "created_at": r.created_at
        }
        for r in rooms
    ]


@router.get("/rooms/{room_id}")
async def get_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get a specific room with details
    """
    service = RoomService(db)
    room = service.get_room(room_id, current_user.id)
    
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    return {
        "id": room.id,
        "name": room.name,
        "description": room.description,
        "room_type": room.room_type,
        "status": room.status,
        "is_private": room.is_private,
        "owner_id": room.owner_id,
        "course_id": room.course_id,
        "research_project_id": room.research_project_id,
        "message_count": room.message_count,
        "document_count": room.document_count,
        "allow_ai_assistant": room.allow_ai_assistant,
        "ai_persona": room.ai_persona,
        "scheduled_start": room.scheduled_start,
        "scheduled_end": room.scheduled_end,
        "last_activity": room.last_activity,
        "created_at": room.created_at
    }


@router.put("/rooms/{room_id}")
async def update_room(
    room_id: int,
    room_data: RoomUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Update room settings
    """
    service = RoomService(db)
    
    try:
        room = service.update_room(
            room_id=room_id,
            owner_id=current_user.id,
            **room_data.dict(exclude_unset=True)
        )
        return {"message": "Room updated", "room_id": room.id}
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.post("/rooms/{room_id}/schedule")
async def schedule_session(
    room_id: int,
    schedule: ScheduleSession,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Schedule a session for a room (e.g., office hours)
    """
    service = RoomService(db)
    
    try:
        room = service.schedule_session(
            room_id=room_id,
            owner_id=current_user.id,
            start_time=schedule.start_time,
            end_time=schedule.end_time
        )
        return {
            "message": "Session scheduled",
            "room_id": room.id,
            "scheduled_start": room.scheduled_start,
            "scheduled_end": room.scheduled_end
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/rooms/{room_id}")
async def archive_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Archive a room (soft delete)
    """
    service = RoomService(db)
    
    if service.archive_room(room_id, current_user.id):
        return {"message": "Room archived"}
    
    raise HTTPException(status_code=404, detail="Room not found or not authorized")


# ==================== Messaging Endpoints ====================

@router.post("/rooms/{room_id}/messages")
async def send_message(
    room_id: int,
    message_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Send a message to a room
    """
    service = MessagingService(db)
    
    message = service.send_message(
        room_id=room_id,
        user_id=current_user.id,
        content=message_data.content,
        message_type=message_data.message_type,
        thread_id=message_data.thread_id,
        reply_to_id=message_data.reply_to_id,
        file_url=message_data.file_url,
        file_name=message_data.file_name
    )
    
    return {
        "id": message.id,
        "content": message.content,
        "message_type": message.message_type,
        "user_id": message.user_id,
        "created_at": message.created_at
    }


@router.get("/rooms/{room_id}/messages")
async def get_messages(
    room_id: int,
    limit: int = Query(50, le=100),
    before_id: Optional[int] = None,
    thread_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get messages from a room
    """
    service = MessagingService(db)
    
    messages = service.get_messages(
        room_id=room_id,
        limit=limit,
        before_id=before_id,
        thread_id=thread_id
    )
    
    return [
        {
            "id": m.id,
            "content": m.content,
            "message_type": m.message_type,
            "user_id": m.user_id,
            "thread_id": m.thread_id,
            "reply_to_id": m.reply_to_id,
            "file_url": m.file_url,
            "file_name": m.file_name,
            "is_pinned": m.is_pinned,
            "reactions": m.reactions,
            "created_at": m.created_at
        }
        for m in messages
    ]


@router.post("/rooms/{room_id}/ai-chat")
async def ai_chat(
    room_id: int,
    request: AIMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get AI assistant response in a room
    
    BRD: Group AI assistant
    """
    service = MessagingService(db)
    
    try:
        # First save user message
        user_msg = service.send_message(
            room_id=room_id,
            user_id=current_user.id,
            content=request.message,
            message_type=MessageType.TEXT
        )
        
        # Get AI response
        ai_response = await service.get_ai_response(
            room_id=room_id,
            user_message=request.message,
            user_id=current_user.id
        )
        
        return {
            "user_message": {
                "id": user_msg.id,
                "content": user_msg.content,
                "created_at": user_msg.created_at
            },
            "ai_response": {
                "id": ai_response.id,
                "content": ai_response.content,
                "ai_model": ai_response.ai_model,
                "created_at": ai_response.created_at
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/messages/{message_id}/pin")
async def pin_message(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Pin a message in a room
    """
    service = MessagingService(db)
    
    try:
        message = service.pin_message(message_id, current_user.id)
        return {"message": "Message pinned", "message_id": message.id}
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.post("/messages/{message_id}/reactions")
async def add_reaction(
    message_id: int,
    reaction: ReactionAdd,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Add a reaction to a message
    """
    service = MessagingService(db)
    
    try:
        message = service.add_reaction(message_id, current_user.id, reaction.emoji)
        return {"message": "Reaction added", "reactions": message.reactions}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ==================== Document Sharing Endpoints ====================

@router.post("/rooms/{room_id}/documents")
async def share_document(
    room_id: int,
    doc_data: DocumentShare,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Share a document in a room
    """
    service = DocumentSharingService(db)
    
    document = service.share_document(
        room_id=room_id,
        user_id=current_user.id,
        title=doc_data.title,
        content=doc_data.content,
        description=doc_data.description,
        file_path=doc_data.file_path,
        file_name=doc_data.file_name,
        mime_type=doc_data.mime_type,
        is_editable=doc_data.is_editable
    )
    
    return {
        "id": document.id,
        "title": document.title,
        "uploaded_at": document.uploaded_at
    }


@router.get("/rooms/{room_id}/documents")
async def get_room_documents(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get all documents shared in a room
    """
    service = DocumentSharingService(db)
    documents = service.get_room_documents(room_id)
    
    return [
        {
            "id": d.id,
            "title": d.title,
            "description": d.description,
            "file_name": d.file_name,
            "mime_type": d.mime_type,
            "is_editable": d.is_editable,
            "ai_summary": d.ai_summary[:200] if d.ai_summary else None,
            "view_count": d.view_count,
            "uploaded_by": d.uploaded_by,
            "uploaded_at": d.uploaded_at
        }
        for d in documents
    ]


@router.post("/documents/{document_id}/summarize")
async def summarize_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Generate AI summary for a shared document
    """
    service = DocumentSharingService(db)
    
    try:
        document = await service.summarize_document(document_id, current_user.id)
        return {
            "document_id": document.id,
            "ai_summary": document.ai_summary
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ==================== Thread Endpoints ====================

@router.post("/rooms/{room_id}/threads")
async def create_thread(
    room_id: int,
    thread_data: ThreadCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Create a new discussion thread
    """
    service = ThreadService(db)
    
    thread = service.create_thread(
        room_id=room_id,
        user_id=current_user.id,
        title=thread_data.title,
        description=thread_data.description,
        tags=thread_data.tags
    )
    
    return {
        "id": thread.id,
        "title": thread.title,
        "created_at": thread.created_at
    }


@router.get("/rooms/{room_id}/threads")
async def get_room_threads(
    room_id: int,
    include_locked: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get all discussion threads in a room
    """
    service = ThreadService(db)
    threads = service.get_room_threads(room_id, include_locked)
    
    return [
        {
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "tags": t.tags,
            "is_pinned": t.is_pinned,
            "is_locked": t.is_locked,
            "is_resolved": t.is_resolved,
            "reply_count": t.reply_count,
            "view_count": t.view_count,
            "created_by": t.created_by,
            "created_at": t.created_at,
            "last_reply_at": t.last_reply_at
        }
        for t in threads
    ]


@router.post("/threads/{thread_id}/pin")
async def pin_thread(
    thread_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Pin a discussion thread
    """
    service = ThreadService(db)
    
    try:
        thread = service.pin_thread(thread_id, current_user.id)
        return {"message": "Thread pinned", "thread_id": thread.id}
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.post("/threads/{thread_id}/resolve")
async def resolve_thread(
    thread_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Mark a thread as resolved
    """
    service = ThreadService(db)
    
    try:
        thread = service.resolve_thread(thread_id, current_user.id)
        return {"message": "Thread resolved", "thread_id": thread.id}
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))


# ==================== Invitation Endpoints ====================

@router.post("/rooms/{room_id}/invitations")
async def create_invitation(
    room_id: int,
    invite_data: InvitationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Create an invitation to join a room
    """
    service = InvitationService(db)
    
    try:
        invitation = service.create_invitation(
            room_id=room_id,
            invited_by=current_user.id,
            invitee_email=invite_data.email,
            message=invite_data.message,
            role=invite_data.role
        )
        
        return {
            "invite_code": invitation.invite_code,
            "expires_at": invitation.expires_at
        }
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.post("/invitations/accept")
async def accept_invitation(
    invite: InvitationAccept,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Accept a room invitation
    """
    service = InvitationService(db)
    
    try:
        invitation, room = service.accept_invitation(
            invite_code=invite.invite_code,
            user_id=current_user.id
        )
        
        return {
            "message": "Invitation accepted",
            "room_id": room.id,
            "room_name": room.name
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/invitations/pending")
async def get_pending_invitations(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get pending invitations for current user
    """
    service = InvitationService(db)
    invitations = service.get_pending_invitations(current_user.email)
    
    return [
        {
            "invite_code": i.invite_code,
            "room_id": i.room_id,
            "message": i.message,
            "role": i.role,
            "expires_at": i.expires_at
        }
        for i in invitations
    ]
