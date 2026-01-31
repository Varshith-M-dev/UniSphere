"""
Coaching & Mentoring API Router

Provides endpoints for:
- AI coaching chat
- Goal management
- Mentor sessions
- Progress tracking

BRD Requirements: 8.2 Coaching & Mentoring Module
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.coaching import (
    CoachingGoal, GoalMilestone, GoalStatus, GoalPriority,
    CoachingSession, SessionType, SessionStatus,
    MentorProfile, MentorAssignment
)
from app.auth.auth_service import current_active_user
from app.services.coaching_service import AICoachService, GoalService


router = APIRouter(prefix="/coaching", tags=["Coaching"])


# ==================== Schemas ====================

class ChatMessage(BaseModel):
    message: str
    session_id: Optional[int] = None
    context_type: Optional[str] = None  # "goal", "course"
    context_id: Optional[int] = None


class GoalCreate(BaseModel):
    title: str
    description: Optional[str] = None
    category: Optional[str] = None
    target_date: Optional[datetime] = None
    course_id: Optional[int] = None
    priority: GoalPriority = GoalPriority.MEDIUM
    milestones: Optional[List[dict]] = None


class GoalUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[GoalStatus] = None
    priority: Optional[GoalPriority] = None
    target_date: Optional[datetime] = None
    progress_percentage: Optional[int] = None


class MilestoneCreate(BaseModel):
    title: str
    description: Optional[str] = None
    target_date: Optional[datetime] = None


class MilestoneComplete(BaseModel):
    evidence_notes: Optional[str] = None


class GoalResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category: Optional[str]
    status: GoalStatus
    priority: GoalPriority
    progress_percentage: int
    target_date: Optional[datetime]
    created_at: datetime
    milestones: List[dict] = []
    
    class Config:
        from_attributes = True


# ==================== AI Coach Endpoints ====================

@router.post("/chat")
async def chat_with_coach(
    chat: ChatMessage,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Send a message to the AI coach and get a response
    
    The AI coach provides:
    - Learning guidance
    - Goal-setting help
    - Study strategies
    - Motivational support
    """
    service = AICoachService(db)
    
    result = await service.chat(
        user_id=current_user.id,
        message=chat.message,
        session_id=chat.session_id,
        context_type=chat.context_type,
        context_id=chat.context_id
    )
    
    return result


@router.post("/chat/stream")
async def stream_chat_with_coach(
    chat: ChatMessage,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Stream a response from the AI coach for real-time display
    """
    service = AICoachService(db)
    
    async def generate():
        async for chunk in service.stream_chat(
            user_id=current_user.id,
            message=chat.message,
            session_id=chat.session_id
        ):
            yield chunk
    
    return StreamingResponse(generate(), media_type="text/plain")


@router.get("/chat/sessions")
async def get_chat_sessions(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get user's AI coaching chat sessions
    """
    sessions = db.query(CoachingSession).filter(
        CoachingSession.student_id == current_user.id,
        CoachingSession.session_type == SessionType.AI_CHAT
    ).order_by(CoachingSession.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": s.id,
            "title": s.title,
            "status": s.status,
            "started_at": s.started_at,
            "created_at": s.created_at
        }
        for s in sessions
    ]


@router.get("/chat/sessions/{session_id}/messages")
async def get_session_messages(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get messages from a specific chat session
    """
    from app.models.coaching import AICoachMessage
    
    # Verify session belongs to user
    session = db.query(CoachingSession).filter(
        CoachingSession.id == session_id,
        CoachingSession.student_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    messages = db.query(AICoachMessage).filter(
        AICoachMessage.session_id == session_id
    ).order_by(AICoachMessage.created_at.asc()).all()
    
    return [
        {
            "id": m.id,
            "role": m.role,
            "content": m.content,
            "created_at": m.created_at
        }
        for m in messages
    ]


@router.get("/recommendations/goals")
async def get_goal_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get AI-generated goal recommendations
    """
    service = AICoachService(db)
    recommendations = await service.get_goal_recommendations(current_user.id)
    
    return {"recommendations": recommendations}


# ==================== Goal Management Endpoints ====================

@router.post("/goals", response_model=GoalResponse)
async def create_goal(
    goal_data: GoalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Create a new learning goal
    """
    service = GoalService(db)
    
    goal = service.create_goal(
        user_id=current_user.id,
        title=goal_data.title,
        description=goal_data.description,
        category=goal_data.category,
        target_date=goal_data.target_date,
        course_id=goal_data.course_id,
        milestones=goal_data.milestones
    )
    
    return GoalResponse(
        id=goal.id,
        title=goal.title,
        description=goal.description,
        category=goal.category,
        status=goal.status,
        priority=goal.priority,
        progress_percentage=goal.progress_percentage,
        target_date=goal.target_date,
        created_at=goal.created_at,
        milestones=[
            {"id": m.id, "title": m.title, "is_completed": m.is_completed, "order": m.order}
            for m in goal.milestones
        ]
    )


@router.get("/goals")
async def get_goals(
    status: Optional[GoalStatus] = None,
    include_completed: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get all goals for the current user
    """
    service = GoalService(db)
    
    goals = service.get_user_goals(
        user_id=current_user.id,
        status=status,
        include_completed=include_completed
    )
    
    return [
        GoalResponse(
            id=g.id,
            title=g.title,
            description=g.description,
            category=g.category,
            status=g.status,
            priority=g.priority,
            progress_percentage=g.progress_percentage,
            target_date=g.target_date,
            created_at=g.created_at,
            milestones=[
                {"id": m.id, "title": m.title, "is_completed": m.is_completed, "order": m.order}
                for m in g.milestones
            ]
        )
        for g in goals
    ]


@router.get("/goals/{goal_id}")
async def get_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get a specific goal by ID
    """
    goal = db.query(CoachingGoal).filter(
        CoachingGoal.id == goal_id,
        CoachingGoal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    return GoalResponse(
        id=goal.id,
        title=goal.title,
        description=goal.description,
        category=goal.category,
        status=goal.status,
        priority=goal.priority,
        progress_percentage=goal.progress_percentage,
        target_date=goal.target_date,
        created_at=goal.created_at,
        milestones=[
            {
                "id": m.id,
                "title": m.title,
                "description": m.description,
                "is_completed": m.is_completed,
                "completed_at": m.completed_at,
                "target_date": m.target_date,
                "order": m.order
            }
            for m in sorted(goal.milestones, key=lambda x: x.order)
        ]
    )


@router.put("/goals/{goal_id}")
async def update_goal(
    goal_id: int,
    goal_data: GoalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Update a goal
    """
    goal = db.query(CoachingGoal).filter(
        CoachingGoal.id == goal_id,
        CoachingGoal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    # Update fields
    if goal_data.title is not None:
        goal.title = goal_data.title
    if goal_data.description is not None:
        goal.description = goal_data.description
    if goal_data.status is not None:
        goal.status = goal_data.status
        if goal_data.status == GoalStatus.COMPLETED:
            goal.completed_at = datetime.utcnow()
    if goal_data.priority is not None:
        goal.priority = goal_data.priority
    if goal_data.target_date is not None:
        goal.target_date = goal_data.target_date
    if goal_data.progress_percentage is not None:
        goal.progress_percentage = min(100, max(0, goal_data.progress_percentage))
    
    db.commit()
    db.refresh(goal)
    
    return {"message": "Goal updated", "goal_id": goal.id}


@router.delete("/goals/{goal_id}")
async def delete_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Delete a goal
    """
    goal = db.query(CoachingGoal).filter(
        CoachingGoal.id == goal_id,
        CoachingGoal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    db.delete(goal)
    db.commit()
    
    return {"message": "Goal deleted"}


# ==================== Milestone Endpoints ====================

@router.post("/goals/{goal_id}/milestones")
async def add_milestone(
    goal_id: int,
    milestone_data: MilestoneCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Add a milestone to a goal
    """
    goal = db.query(CoachingGoal).filter(
        CoachingGoal.id == goal_id,
        CoachingGoal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    # Get next order
    max_order = max([m.order for m in goal.milestones], default=0)
    
    milestone = GoalMilestone(
        goal_id=goal_id,
        title=milestone_data.title,
        description=milestone_data.description,
        target_date=milestone_data.target_date,
        order=max_order + 1
    )
    
    db.add(milestone)
    db.commit()
    db.refresh(milestone)
    
    return {
        "id": milestone.id,
        "title": milestone.title,
        "order": milestone.order,
        "is_completed": milestone.is_completed
    }


@router.post("/milestones/{milestone_id}/complete")
async def complete_milestone(
    milestone_id: int,
    data: MilestoneComplete,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Mark a milestone as completed
    """
    service = GoalService(db)
    
    try:
        milestone = service.complete_milestone(
            milestone_id=milestone_id,
            user_id=current_user.id,
            evidence_notes=data.evidence_notes
        )
        
        return {
            "message": "Milestone completed",
            "milestone_id": milestone.id,
            "goal_progress": milestone.goal.progress_percentage if milestone.goal else 0
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ==================== Stats Endpoints ====================

@router.get("/stats")
async def get_coaching_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get coaching statistics for the user
    """
    service = GoalService(db)
    goal_stats = service.get_goal_stats(current_user.id)
    
    # Get session count
    session_count = db.query(CoachingSession).filter(
        CoachingSession.student_id == current_user.id
    ).count()
    
    ai_session_count = db.query(CoachingSession).filter(
        CoachingSession.student_id == current_user.id,
        CoachingSession.session_type == SessionType.AI_CHAT
    ).count()
    
    return {
        "goals": goal_stats,
        "sessions": {
            "total": session_count,
            "ai_sessions": ai_session_count
        }
    }


# ==================== Mentor & Scheduling Endpoints ====================

@router.get("/mentors")
async def get_available_mentors(
    expertise: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get available mentors
    """
    query = db.query(MentorProfile).filter(
        MentorProfile.is_available == True,
        MentorProfile.current_mentees < MentorProfile.max_mentees
    )
    
    mentors = query.all()
    
    return [
        {
            "id": m.id,
            "user_id": m.user_id,
            "title": m.title,
            "bio": m.bio,
            "expertise_areas": m.expertise_areas,
            "average_rating": m.average_rating,
            "total_sessions": m.total_sessions
        }
        for m in mentors
    ]


@router.get("/mentors/{mentor_id}/availability")
async def get_mentor_availability(
    mentor_id: int,
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get available time slots for a mentor
    """
    from app.services.scheduling_service import SchedulingService
    
    service = SchedulingService(db)
    slots = service.get_mentor_availability(
        mentor_id=mentor_id,
        start_date=start_date,
        end_date=end_date
    )
    
    return {"slots": slots}


class SessionBooking(BaseModel):
    mentor_id: int
    scheduled_at: datetime
    session_type: SessionType = SessionType.VIDEO_CALL
    title: Optional[str] = None
    agenda: Optional[str] = None
    goal_id: Optional[int] = None


@router.post("/sessions/book")
async def book_session(
    booking: SessionBooking,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Book a mentoring session
    """
    from app.services.scheduling_service import SchedulingService
    
    service = SchedulingService(db)
    
    try:
        session = service.book_session(
            student_id=current_user.id,
            mentor_id=booking.mentor_id,
            scheduled_at=booking.scheduled_at,
            session_type=booking.session_type,
            title=booking.title,
            agenda=booking.agenda,
            goal_id=booking.goal_id
        )
        
        return {
            "message": "Session booked successfully",
            "session_id": session.id,
            "scheduled_at": session.scheduled_at
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/sessions")
async def get_my_sessions(
    status: Optional[SessionStatus] = None,
    upcoming_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get user's mentoring sessions
    """
    from app.services.scheduling_service import SchedulingService
    
    service = SchedulingService(db)
    sessions = service.get_user_sessions(
        user_id=current_user.id,
        status=status,
        upcoming_only=upcoming_only
    )
    
    return [
        {
            "id": s.id,
            "session_type": s.session_type,
            "status": s.status,
            "title": s.title,
            "scheduled_at": s.scheduled_at,
            "duration_minutes": s.duration_minutes,
            "mentor_id": s.mentor_id,
            "goal_id": s.goal_id
        }
        for s in sessions
    ]


@router.post("/sessions/{session_id}/cancel")
async def cancel_session(
    session_id: int,
    reason: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Cancel a scheduled session
    """
    from app.services.scheduling_service import SchedulingService
    
    service = SchedulingService(db)
    
    try:
        session = service.cancel_session(
            session_id=session_id,
            user_id=current_user.id,
            reason=reason
        )
        return {"message": "Session cancelled", "session_id": session.id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/sessions/{session_id}/start")
async def start_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Start a scheduled session
    """
    from app.services.scheduling_service import SchedulingService
    
    service = SchedulingService(db)
    
    try:
        session = service.start_session(session_id, current_user.id)
        return {"message": "Session started", "session_id": session.id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


class SessionComplete(BaseModel):
    notes: Optional[str] = None
    action_items: Optional[List[str]] = None


@router.post("/sessions/{session_id}/complete")
async def complete_session(
    session_id: int,
    data: SessionComplete,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Complete a session
    """
    from app.services.scheduling_service import SchedulingService
    
    service = SchedulingService(db)
    
    try:
        session = service.complete_session(
            session_id=session_id,
            user_id=current_user.id,
            notes=data.notes,
            action_items=data.action_items
        )
        return {
            "message": "Session completed",
            "session_id": session.id,
            "duration_minutes": session.duration_minutes
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


class SessionRating(BaseModel):
    rating: int = Query(..., ge=1, le=5)
    feedback: Optional[str] = None


@router.post("/sessions/{session_id}/rate")
async def rate_session(
    session_id: int,
    data: SessionRating,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Rate a completed session
    """
    from app.services.scheduling_service import SchedulingService
    
    service = SchedulingService(db)
    
    try:
        session = service.rate_session(
            session_id=session_id,
            user_id=current_user.id,
            rating=data.rating,
            feedback=data.feedback
        )
        return {"message": "Rating submitted", "session_id": session.id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
