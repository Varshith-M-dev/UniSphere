"""
Mentor Scheduling Service

Provides scheduling functionality for human mentoring sessions

BRD Requirements:
- Human mentoring scheduling (8.2)
- Calendar integration
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import json

from app.models.coaching import (
    MentorProfile, MentorAssignment, CoachingSession,
    SessionType, SessionStatus
)
from app.models.user import User


class SchedulingService:
    """
    Mentor scheduling and availability management
    
    Features:
    - Mentor availability management
    - Session booking
    - Calendar slot generation
    - Conflict detection
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_mentor_availability(
        self,
        mentor_id: int,
        start_date: datetime,
        end_date: datetime
    ) -> List[Dict]:
        """
        Get available time slots for a mentor
        
        Args:
            mentor_id: Mentor profile ID
            start_date: Start of date range
            end_date: End of date range
            
        Returns:
            List of available time slots
        """
        mentor = self.db.query(MentorProfile).filter(
            MentorProfile.id == mentor_id
        ).first()
        
        if not mentor or not mentor.is_available:
            return []
        
        # Get existing bookings in the date range
        existing_sessions = self.db.query(CoachingSession).filter(
            and_(
                CoachingSession.mentor_id == mentor_id,
                CoachingSession.status.in_([SessionStatus.SCHEDULED, SessionStatus.IN_PROGRESS]),
                CoachingSession.scheduled_at >= start_date,
                CoachingSession.scheduled_at <= end_date
            )
        ).all()
        
        booked_times = set()
        for session in existing_sessions:
            if session.scheduled_at:
                booked_times.add(session.scheduled_at.replace(second=0, microsecond=0))
        
        # Generate available slots based on mentor's schedule
        available_slots = []
        schedule = mentor.availability_schedule or self._get_default_schedule()
        session_duration = mentor.session_duration_minutes or 30
        
        current_date = start_date.date()
        end_date_only = end_date.date()
        
        while current_date <= end_date_only:
            day_name = current_date.strftime("%A").lower()
            day_schedule = schedule.get(day_name, [])
            
            for time_range in day_schedule:
                start_time = datetime.strptime(time_range["start"], "%H:%M").time()
                end_time = datetime.strptime(time_range["end"], "%H:%M").time()
                
                slot_start = datetime.combine(current_date, start_time)
                slot_end = datetime.combine(current_date, end_time)
                
                while slot_start + timedelta(minutes=session_duration) <= slot_end:
                    # Check if slot is in the future and not booked
                    if slot_start > datetime.utcnow() and slot_start not in booked_times:
                        available_slots.append({
                            "datetime": slot_start.isoformat(),
                            "duration_minutes": session_duration,
                            "mentor_id": mentor_id
                        })
                    
                    slot_start += timedelta(minutes=session_duration)
            
            current_date += timedelta(days=1)
        
        return available_slots
    
    def _get_default_schedule(self) -> Dict:
        """Default weekly schedule (Mon-Fri 9am-5pm)"""
        return {
            "monday": [{"start": "09:00", "end": "17:00"}],
            "tuesday": [{"start": "09:00", "end": "17:00"}],
            "wednesday": [{"start": "09:00", "end": "17:00"}],
            "thursday": [{"start": "09:00", "end": "17:00"}],
            "friday": [{"start": "09:00", "end": "17:00"}],
            "saturday": [],
            "sunday": []
        }
    
    def book_session(
        self,
        student_id: int,
        mentor_id: int,
        scheduled_at: datetime,
        session_type: SessionType = SessionType.VIDEO_CALL,
        title: Optional[str] = None,
        agenda: Optional[str] = None,
        goal_id: Optional[int] = None
    ) -> CoachingSession:
        """
        Book a mentoring session
        
        Args:
            student_id: Student user ID
            mentor_id: Mentor profile ID
            scheduled_at: Scheduled datetime
            session_type: Type of session
            title: Session title
            agenda: Session agenda
            goal_id: Related goal ID
            
        Returns:
            Created CoachingSession
        """
        mentor = self.db.query(MentorProfile).filter(
            MentorProfile.id == mentor_id
        ).first()
        
        if not mentor:
            raise ValueError("Mentor not found")
        
        if not mentor.is_available:
            raise ValueError("Mentor is not available")
        
        # Check for conflicts
        if self._has_conflict(mentor_id, scheduled_at, mentor.session_duration_minutes):
            raise ValueError("Time slot is not available")
        
        # Create session
        session = CoachingSession(
            student_id=student_id,
            mentor_id=mentor_id,
            session_type=session_type,
            status=SessionStatus.SCHEDULED,
            title=title or f"Mentoring Session with {mentor.title}",
            agenda=agenda,
            scheduled_at=scheduled_at,
            duration_minutes=mentor.session_duration_minutes,
            goal_id=goal_id
        )
        
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        return session
    
    def _has_conflict(
        self,
        mentor_id: int,
        scheduled_at: datetime,
        duration_minutes: int
    ) -> bool:
        """Check if there's a scheduling conflict"""
        session_end = scheduled_at + timedelta(minutes=duration_minutes)
        
        conflict = self.db.query(CoachingSession).filter(
            and_(
                CoachingSession.mentor_id == mentor_id,
                CoachingSession.status.in_([SessionStatus.SCHEDULED, SessionStatus.IN_PROGRESS]),
                # Check for overlap
                or_(
                    and_(
                        CoachingSession.scheduled_at <= scheduled_at,
                        CoachingSession.scheduled_at + timedelta(minutes=duration_minutes) > scheduled_at
                    ),
                    and_(
                        CoachingSession.scheduled_at < session_end,
                        CoachingSession.scheduled_at >= scheduled_at
                    )
                )
            )
        ).first()
        
        return conflict is not None
    
    def cancel_session(
        self,
        session_id: int,
        user_id: int,
        reason: Optional[str] = None
    ) -> CoachingSession:
        """
        Cancel a scheduled session
        
        Args:
            session_id: Session ID
            user_id: User requesting cancellation
            reason: Cancellation reason
            
        Returns:
            Updated session
        """
        session = self.db.query(CoachingSession).filter(
            CoachingSession.id == session_id,
            or_(
                CoachingSession.student_id == user_id,
                CoachingSession.mentor_id == self.db.query(MentorProfile.id).filter(
                    MentorProfile.user_id == user_id
                ).scalar_subquery()
            )
        ).first()
        
        if not session:
            raise ValueError("Session not found or access denied")
        
        if session.status not in [SessionStatus.SCHEDULED]:
            raise ValueError("Session cannot be cancelled")
        
        session.status = SessionStatus.CANCELLED
        if reason:
            session.notes = f"Cancelled: {reason}"
        
        self.db.commit()
        self.db.refresh(session)
        
        return session
    
    def get_user_sessions(
        self,
        user_id: int,
        status: Optional[SessionStatus] = None,
        upcoming_only: bool = False
    ) -> List[CoachingSession]:
        """
        Get sessions for a user (as student or mentor)
        """
        # Check if user is a mentor
        mentor_profile = self.db.query(MentorProfile).filter(
            MentorProfile.user_id == user_id
        ).first()
        
        query = self.db.query(CoachingSession).filter(
            or_(
                CoachingSession.student_id == user_id,
                CoachingSession.mentor_id == mentor_profile.id if mentor_profile else False
            )
        )
        
        if status:
            query = query.filter(CoachingSession.status == status)
        
        if upcoming_only:
            query = query.filter(
                CoachingSession.scheduled_at >= datetime.utcnow(),
                CoachingSession.status == SessionStatus.SCHEDULED
            )
        
        return query.order_by(CoachingSession.scheduled_at.desc()).all()
    
    def start_session(self, session_id: int, user_id: int) -> CoachingSession:
        """Mark a session as started"""
        session = self.db.query(CoachingSession).filter(
            CoachingSession.id == session_id,
            CoachingSession.status == SessionStatus.SCHEDULED
        ).first()
        
        if not session:
            raise ValueError("Session not found or already started")
        
        session.status = SessionStatus.IN_PROGRESS
        session.started_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(session)
        
        return session
    
    def complete_session(
        self,
        session_id: int,
        user_id: int,
        notes: Optional[str] = None,
        action_items: Optional[List[str]] = None
    ) -> CoachingSession:
        """Complete a session"""
        session = self.db.query(CoachingSession).filter(
            CoachingSession.id == session_id,
            CoachingSession.status == SessionStatus.IN_PROGRESS
        ).first()
        
        if not session:
            raise ValueError("Session not found or not in progress")
        
        session.status = SessionStatus.COMPLETED
        session.ended_at = datetime.utcnow()
        
        if notes:
            session.notes = notes
        if action_items:
            session.action_items = action_items
        
        # Calculate duration
        if session.started_at:
            duration = (session.ended_at - session.started_at).total_seconds() / 60
            session.duration_minutes = int(duration)
        
        # Update mentor stats
        if session.mentor_id:
            mentor = self.db.query(MentorProfile).filter(
                MentorProfile.id == session.mentor_id
            ).first()
            if mentor:
                mentor.total_sessions += 1
        
        self.db.commit()
        self.db.refresh(session)
        
        return session
    
    def rate_session(
        self,
        session_id: int,
        user_id: int,
        rating: int,
        feedback: Optional[str] = None
    ) -> CoachingSession:
        """Rate a completed session"""
        session = self.db.query(CoachingSession).filter(
            CoachingSession.id == session_id,
            CoachingSession.student_id == user_id,
            CoachingSession.status == SessionStatus.COMPLETED
        ).first()
        
        if not session:
            raise ValueError("Session not found or cannot be rated")
        
        session.student_rating = max(1, min(5, rating))
        if feedback:
            session.student_feedback = feedback
        
        # Update mentor average rating
        if session.mentor_id:
            mentor = self.db.query(MentorProfile).filter(
                MentorProfile.id == session.mentor_id
            ).first()
            if mentor:
                mentor.total_reviews += 1
                # Recalculate average (simplified)
                total_rating = mentor.average_rating * (mentor.total_reviews - 1) + rating
                mentor.average_rating = total_rating / mentor.total_reviews
        
        self.db.commit()
        self.db.refresh(session)
        
        return session
