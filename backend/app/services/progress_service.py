"""
Progress Service

Business logic for tracking and calculating learning progress

BRD Requirement: Track student progress and engagement
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import Dict, List, Optional
from datetime import datetime, timedelta

from app.models.enrollment import Enrollment, EnrollmentStatus
from app.models.progress import ProgressRecord, LearningGoal
from app.models.course import Course, Chapter, Section
from app.models.assessment import QuizAttempt


class ProgressService:
    """
    Service for managing learning progress
    
    Provides:
    - Progress calculation and aggregation
    - Learning analytics
    - Goal tracking
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_course_progress(self, user_id: int, course_id: int) -> Dict:
        """
        Get detailed progress for a user in a course
        
        Returns:
            Dict with overall progress and per-chapter breakdown
        """
        enrollment = self.db.query(Enrollment).filter(
            and_(
                Enrollment.user_id == user_id,
                Enrollment.course_id == course_id
            )
        ).first()
        
        if not enrollment:
            return None
        
        # Get all sections in course
        sections = self.db.query(Section).join(Chapter).filter(
            Chapter.course_id == course_id
        ).all()
        
        total_sections = len(sections)
        section_ids = [s.id for s in sections]
        
        # Get progress records
        progress_records = self.db.query(ProgressRecord).filter(
            and_(
                ProgressRecord.enrollment_id == enrollment.id,
                ProgressRecord.section_id.in_(section_ids)
            )
        ).all()
        
        progress_by_section = {p.section_id: p for p in progress_records}
        
        # Calculate per-chapter progress
        chapters = self.db.query(Chapter).filter(
            Chapter.course_id == course_id
        ).order_by(Chapter.order).all()
        
        chapter_progress = []
        completed_sections = 0
        total_time_spent = 0
        
        for chapter in chapters:
            chapter_sections = [s for s in sections if s.chapter_id == chapter.id]
            chapter_completed = sum(
                1 for s in chapter_sections 
                if progress_by_section.get(s.id) and progress_by_section[s.id].is_completed
            )
            completed_sections += chapter_completed
            
            # Time spent on chapter
            chapter_time = sum(
                progress_by_section.get(s.id).time_spent_seconds or 0
                for s in chapter_sections
                if progress_by_section.get(s.id)
            )
            total_time_spent += chapter_time
            
            chapter_progress.append({
                "chapter_id": chapter.id,
                "title": chapter.title,
                "total_sections": len(chapter_sections),
                "completed_sections": chapter_completed,
                "progress_percentage": int((chapter_completed / len(chapter_sections) * 100)) if chapter_sections else 0,
                "time_spent_minutes": chapter_time // 60
            })
        
        return {
            "enrollment_id": enrollment.id,
            "course_id": course_id,
            "status": enrollment.status.value,
            "enrolled_at": enrollment.enrolled_at.isoformat() if enrollment.enrolled_at else None,
            "started_at": enrollment.started_at.isoformat() if enrollment.started_at else None,
            "last_accessed_at": enrollment.last_accessed_at.isoformat() if enrollment.last_accessed_at else None,
            "overall_progress": {
                "total_sections": total_sections,
                "completed_sections": completed_sections,
                "percentage": int((completed_sections / total_sections * 100)) if total_sections else 0,
                "total_time_spent_minutes": total_time_spent // 60
            },
            "chapters": chapter_progress
        }
    
    def get_user_dashboard_stats(self, user_id: int) -> Dict:
        """
        Get dashboard statistics for a user
        
        Returns:
            Dict with enrollment counts, recent activity, and goals
        """
        # Enrollment stats
        enrollments = self.db.query(Enrollment).filter(
            Enrollment.user_id == user_id
        ).all()
        
        active_count = sum(1 for e in enrollments if e.status == EnrollmentStatus.ACTIVE)
        completed_count = sum(1 for e in enrollments if e.status == EnrollmentStatus.COMPLETED)
        
        # Recent activity (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_progress = self.db.query(ProgressRecord).join(Enrollment).filter(
            and_(
                Enrollment.user_id == user_id,
                ProgressRecord.last_accessed_at >= week_ago
            )
        ).count()
        
        # Learning goals
        active_goals = self.db.query(LearningGoal).filter(
            and_(
                LearningGoal.user_id == user_id,
                LearningGoal.is_completed == False
            )
        ).count()
        
        completed_goals = self.db.query(LearningGoal).filter(
            and_(
                LearningGoal.user_id == user_id,
                LearningGoal.is_completed == True
            )
        ).count()
        
        # Quiz performance
        quiz_attempts = self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.user_id == user_id,
                QuizAttempt.is_submitted == True
            )
        ).all()
        
        avg_quiz_score = 0
        if quiz_attempts:
            avg_quiz_score = sum(a.percentage or 0 for a in quiz_attempts) / len(quiz_attempts)
        
        return {
            "enrollments": {
                "total": len(enrollments),
                "active": active_count,
                "completed": completed_count
            },
            "activity": {
                "sections_accessed_this_week": recent_progress
            },
            "goals": {
                "active": active_goals,
                "completed": completed_goals
            },
            "quizzes": {
                "total_attempts": len(quiz_attempts),
                "average_score": round(avg_quiz_score, 1)
            }
        }
    
    def get_learning_streak(self, user_id: int) -> Dict:
        """
        Calculate learning streak (consecutive days of activity)
        
        BRD Requirement: Increase student engagement
        """
        # Get all progress records with activity dates
        progress_dates = self.db.query(
            func.date(ProgressRecord.last_accessed_at).label('activity_date')
        ).join(Enrollment).filter(
            and_(
                Enrollment.user_id == user_id,
                ProgressRecord.last_accessed_at.isnot(None)
            )
        ).distinct().order_by(func.date(ProgressRecord.last_accessed_at).desc()).all()
        
        if not progress_dates:
            return {"current_streak": 0, "longest_streak": 0}
        
        dates = [p.activity_date for p in progress_dates]
        
        # Calculate current streak
        current_streak = 0
        today = datetime.utcnow().date()
        
        for i, date in enumerate(dates):
            expected_date = today - timedelta(days=i)
            if date == expected_date:
                current_streak += 1
            else:
                break
        
        # Calculate longest streak
        longest_streak = 1
        current_run = 1
        
        for i in range(1, len(dates)):
            if (dates[i-1] - dates[i]).days == 1:
                current_run += 1
                longest_streak = max(longest_streak, current_run)
            else:
                current_run = 1
        
        return {
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "last_activity_date": dates[0].isoformat() if dates else None
        }
    
    def update_section_progress(
        self, 
        enrollment_id: int, 
        section_id: int, 
        progress_percentage: int,
        time_spent_seconds: int = 0
    ) -> ProgressRecord:
        """
        Update progress for a section
        """
        progress = self.db.query(ProgressRecord).filter(
            and_(
                ProgressRecord.enrollment_id == enrollment_id,
                ProgressRecord.section_id == section_id
            )
        ).first()
        
        if not progress:
            progress = ProgressRecord(
                enrollment_id=enrollment_id,
                section_id=section_id
            )
            self.db.add(progress)
        
        progress.progress_percentage = min(100, max(0, progress_percentage))
        progress.time_spent_seconds = (progress.time_spent_seconds or 0) + time_spent_seconds
        progress.last_accessed_at = datetime.utcnow()
        
        if progress.progress_percentage >= 100:
            progress.mark_complete()
        
        self.db.commit()
        self.db.refresh(progress)
        
        return progress
    
    def create_learning_goal(
        self,
        user_id: int,
        title: str,
        description: str = None,
        target_date: datetime = None,
        course_id: int = None
    ) -> LearningGoal:
        """
        Create a new learning goal
        
        BRD Requirement: Goal setting and progress tracking
        """
        goal = LearningGoal(
            user_id=user_id,
            title=title,
            description=description,
            target_date=target_date,
            course_id=course_id
        )
        
        self.db.add(goal)
        self.db.commit()
        self.db.refresh(goal)
        
        return goal
    
    def get_user_goals(self, user_id: int, include_completed: bool = False) -> List[LearningGoal]:
        """
        Get learning goals for a user
        """
        query = self.db.query(LearningGoal).filter(
            LearningGoal.user_id == user_id
        )
        
        if not include_completed:
            query = query.filter(LearningGoal.is_completed == False)
        
        return query.order_by(LearningGoal.target_date.asc().nullsfirst()).all()
