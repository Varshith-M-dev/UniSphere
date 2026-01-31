"""
Progress Tracking API Router

Provides endpoints for:
- Progress tracking and updates
- Learning analytics dashboard
- Learning goals management

BRD Requirements: Learning progress dashboards (8.6)
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.progress import LearningGoal
from app.models.enrollment import Enrollment
from app.auth.auth_service import current_active_user
from app.services.progress_service import ProgressService

router = APIRouter(prefix="/progress", tags=["Progress"])


# ==================== Pydantic Schemas ====================

class ProgressUpdate(BaseModel):
    progress_percentage: int
    time_spent_seconds: int = 0


class GoalCreate(BaseModel):
    title: str
    description: Optional[str] = None
    target_date: Optional[datetime] = None
    course_id: Optional[int] = None


class GoalResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    target_date: Optional[datetime]
    course_id: Optional[int]
    progress_percentage: int
    is_completed: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class GoalUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    target_date: Optional[datetime] = None
    progress_percentage: Optional[int] = None


class DashboardStats(BaseModel):
    enrollments: dict
    activity: dict
    goals: dict
    quizzes: dict


class LearningStreak(BaseModel):
    current_streak: int
    longest_streak: int
    last_activity_date: Optional[str]


# ==================== Progress Endpoints ====================

@router.get("/courses/{course_id}")
async def get_course_progress(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get detailed progress for a course
    
    Returns overall and per-chapter progress breakdown
    """
    service = ProgressService(db)
    progress = service.get_course_progress(current_user.id, course_id)
    
    if not progress:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    
    return progress


@router.put("/courses/{course_id}/sections/{section_id}")
async def update_section_progress(
    course_id: int,
    section_id: int,
    progress_data: ProgressUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Update progress for a section
    
    Track completion percentage and time spent
    """
    # Get enrollment
    enrollment = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id,
        Enrollment.course_id == course_id
    ).first()
    
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    
    service = ProgressService(db)
    progress = service.update_section_progress(
        enrollment_id=enrollment.id,
        section_id=section_id,
        progress_percentage=progress_data.progress_percentage,
        time_spent_seconds=progress_data.time_spent_seconds
    )
    
    return {
        "section_id": section_id,
        "progress_percentage": progress.progress_percentage,
        "is_completed": progress.is_completed,
        "time_spent_seconds": progress.time_spent_seconds
    }


# ==================== Dashboard Analytics ====================

@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get dashboard statistics for current user
    
    BRD Requirement: Learning progress dashboards
    """
    service = ProgressService(db)
    return service.get_user_dashboard_stats(current_user.id)


@router.get("/streak", response_model=LearningStreak)
async def get_learning_streak(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get learning streak information
    
    BRD Requirement: Increase student engagement
    """
    service = ProgressService(db)
    return service.get_learning_streak(current_user.id)


# ==================== Learning Goals ====================

@router.get("/goals", response_model=List[GoalResponse])
async def get_learning_goals(
    include_completed: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get user's learning goals
    
    BRD Requirement: Goal setting and progress tracking
    """
    service = ProgressService(db)
    return service.get_user_goals(current_user.id, include_completed)


@router.post("/goals", response_model=GoalResponse)
async def create_learning_goal(
    goal_data: GoalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Create a new learning goal
    """
    service = ProgressService(db)
    return service.create_learning_goal(
        user_id=current_user.id,
        title=goal_data.title,
        description=goal_data.description,
        target_date=goal_data.target_date,
        course_id=goal_data.course_id
    )


@router.put("/goals/{goal_id}", response_model=GoalResponse)
async def update_learning_goal(
    goal_id: int,
    goal_data: GoalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Update a learning goal
    """
    goal = db.query(LearningGoal).filter(
        LearningGoal.id == goal_id,
        LearningGoal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    # Update fields
    if goal_data.title is not None:
        goal.title = goal_data.title
    if goal_data.description is not None:
        goal.description = goal_data.description
    if goal_data.target_date is not None:
        goal.target_date = goal_data.target_date
    if goal_data.progress_percentage is not None:
        goal.progress_percentage = min(100, max(0, goal_data.progress_percentage))
        if goal.progress_percentage >= 100:
            goal.is_completed = True
            goal.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(goal)
    
    return goal


@router.delete("/goals/{goal_id}")
async def delete_learning_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Delete a learning goal
    """
    goal = db.query(LearningGoal).filter(
        LearningGoal.id == goal_id,
        LearningGoal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    db.delete(goal)
    db.commit()
    
    return {"message": "Goal deleted successfully"}


@router.put("/goals/{goal_id}/complete")
async def complete_learning_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Mark a learning goal as complete
    """
    goal = db.query(LearningGoal).filter(
        LearningGoal.id == goal_id,
        LearningGoal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    goal.is_completed = True
    goal.progress_percentage = 100
    goal.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(goal)
    
    return {"message": "Goal marked as complete", "goal_id": goal.id}
