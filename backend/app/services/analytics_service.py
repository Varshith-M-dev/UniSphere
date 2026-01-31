"""
Analytics & Reporting Service

Provides analytics computation and reporting including:
- Learning progress analytics
- Research productivity metrics
- Engagement tracking
- Report generation

BRD Requirements: 8.6 Analytics & Reporting
"""

from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, desc
from typing import List, Dict, Optional, Tuple
from datetime import datetime, date, timedelta
import json
import csv
import io

from app.models.analytics import (
    UserMetric, CourseMetric, ResearchMetric,
    InstitutionalMetric, Report, Dashboard,
    LearningStreak, MetricType, ReportType,
    ReportFormat, TimeGranularity
)
from app.models.user import User, UserRole
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.progress import ProgressRecord, AIInteraction
from app.models.assessment import QuizAttempt
from app.models.research import ResearchProject, ResearchDocument
from app.models.coaching import CoachingGoal, CoachingSession
from app.models.collaboration import CollaborationRoom, RoomMessage
from app.config import settings


class AnalyticsService:
    """
    Core analytics computation
    
    BRD: Learning progress dashboards
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def compute_user_metrics(
        self,
        user_id: int,
        metric_date: date = None
    ) -> UserMetric:
        """Compute daily metrics for a user"""
        metric_date = metric_date or date.today()
        
        # Check if metrics already exist
        existing = self.db.query(UserMetric).filter(
            and_(
                UserMetric.user_id == user_id,
                UserMetric.metric_date == metric_date
            )
        ).first()
        
        if existing:
            return existing
        
        # Compute learning metrics
        enrollments = self.db.query(func.count(Enrollment.id)).filter(
            Enrollment.user_id == user_id
        ).scalar() or 0
        
        completions = self.db.query(func.count(Enrollment.id)).filter(
            and_(
                Enrollment.user_id == user_id,
                Enrollment.status == "completed"
            )
        ).scalar() or 0
        
        # Progress records
        progress_today = self.db.query(ProgressRecord).filter(
            and_(
                ProgressRecord.user_id == user_id,
                func.date(ProgressRecord.updated_at) == metric_date
            )
        ).all()
        
        sections_completed = len([p for p in progress_today if p.is_completed])
        study_time = sum([p.time_spent or 0 for p in progress_today])
        
        # Quiz attempts
        quiz_attempts = self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.user_id == user_id,
                func.date(QuizAttempt.started_at) == metric_date
            )
        ).all()
        
        avg_score = None
        if quiz_attempts:
            scores = [a.score for a in quiz_attempts if a.score is not None]
            avg_score = sum(scores) / len(scores) if scores else None
        
        # AI interactions
        ai_count = self.db.query(func.count(AIInteraction.id)).filter(
            and_(
                AIInteraction.user_id == user_id,
                func.date(AIInteraction.created_at) == metric_date
            )
        ).scalar() or 0
        
        # Messages sent
        messages_count = self.db.query(func.count(RoomMessage.id)).filter(
            and_(
                RoomMessage.user_id == user_id,
                func.date(RoomMessage.created_at) == metric_date
            )
        ).scalar() or 0
        
        # Research projects
        research_count = self.db.query(func.count(ResearchProject.id)).filter(
            ResearchProject.user_id == user_id
        ).scalar() or 0
        
        # Coaching goals
        goals_count = self.db.query(func.count(CoachingGoal.id)).filter(
            CoachingGoal.user_id == user_id
        ).scalar() or 0
        
        goals_completed = self.db.query(func.count(CoachingGoal.id)).filter(
            and_(
                CoachingGoal.user_id == user_id,
                CoachingGoal.status == "completed"
            )
        ).scalar() or 0
        
        # Compute engagement score (0-100)
        engagement_score = min(100, (
            (min(study_time, 120) / 120) * 30 +  # Study time (max 30 pts)
            (min(ai_count, 10) / 10) * 20 +      # AI usage (max 20 pts)
            (min(messages_count, 20) / 20) * 20 + # Collaboration (max 20 pts)
            (min(len(quiz_attempts), 5) / 5) * 30  # Assessment (max 30 pts)
        ))
        
        # Compute progress score
        progress_score = 0
        if enrollments > 0:
            progress_score = (completions / enrollments) * 100
        
        # Create metric record
        metric = UserMetric(
            user_id=user_id,
            metric_date=metric_date,
            metric_type=MetricType.LEARNING,
            courses_enrolled=enrollments,
            courses_completed=completions,
            sections_completed=sections_completed,
            study_time_minutes=study_time,
            quiz_attempts=len(quiz_attempts),
            quiz_avg_score=avg_score,
            ai_interactions=ai_count,
            messages_sent=messages_count,
            research_projects=research_count,
            goals_created=goals_count,
            goals_completed=goals_completed,
            engagement_score=engagement_score,
            progress_score=progress_score
        )
        
        self.db.add(metric)
        self.db.commit()
        self.db.refresh(metric)
        
        return metric
    
    def get_user_analytics_summary(
        self,
        user_id: int,
        days: int = 30
    ) -> Dict:
        """Get analytics summary for a user over a period"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        
        metrics = self.db.query(UserMetric).filter(
            and_(
                UserMetric.user_id == user_id,
                UserMetric.metric_date >= start_date,
                UserMetric.metric_date <= end_date
            )
        ).order_by(UserMetric.metric_date).all()
        
        if not metrics:
            return {
                "period_days": days,
                "total_study_time": 0,
                "avg_daily_study": 0,
                "total_sections": 0,
                "total_quizzes": 0,
                "avg_quiz_score": None,
                "ai_interactions": 0,
                "engagement_trend": [],
                "current_engagement": 0
            }
        
        total_study = sum(m.study_time_minutes or 0 for m in metrics)
        total_sections = sum(m.sections_completed or 0 for m in metrics)
        total_quizzes = sum(m.quiz_attempts or 0 for m in metrics)
        total_ai = sum(m.ai_interactions or 0 for m in metrics)
        
        scores = [m.quiz_avg_score for m in metrics if m.quiz_avg_score is not None]
        avg_score = sum(scores) / len(scores) if scores else None
        
        engagement_trend = [
            {"date": m.metric_date.isoformat(), "score": m.engagement_score or 0}
            for m in metrics
        ]
        
        return {
            "period_days": days,
            "total_study_time": total_study,
            "avg_daily_study": total_study / len(metrics) if metrics else 0,
            "total_sections": total_sections,
            "total_quizzes": total_quizzes,
            "avg_quiz_score": avg_score,
            "ai_interactions": total_ai,
            "engagement_trend": engagement_trend,
            "current_engagement": metrics[-1].engagement_score if metrics else 0
        }
    
    def compute_course_metrics(
        self,
        course_id: int,
        metric_date: date = None
    ) -> CourseMetric:
        """Compute daily metrics for a course"""
        metric_date = metric_date or date.today()
        
        # Check existing
        existing = self.db.query(CourseMetric).filter(
            and_(
                CourseMetric.course_id == course_id,
                CourseMetric.metric_date == metric_date
            )
        ).first()
        
        if existing:
            return existing
        
        # Enrollments
        total_enrollments = self.db.query(func.count(Enrollment.id)).filter(
            Enrollment.course_id == course_id
        ).scalar() or 0
        
        active_learners = self.db.query(func.count(Enrollment.id)).filter(
            and_(
                Enrollment.course_id == course_id,
                Enrollment.status == "active"
            )
        ).scalar() or 0
        
        completions = self.db.query(func.count(Enrollment.id)).filter(
            and_(
                Enrollment.course_id == course_id,
                Enrollment.status == "completed"
            )
        ).scalar() or 0
        
        # Calculate completion rate
        avg_completion = 0
        if total_enrollments > 0:
            avg_completion = (completions / total_enrollments) * 100
        
        # Create metric
        metric = CourseMetric(
            course_id=course_id,
            metric_date=metric_date,
            total_enrollments=total_enrollments,
            active_learners=active_learners,
            completions=completions,
            avg_completion_rate=avg_completion
        )
        
        self.db.add(metric)
        self.db.commit()
        self.db.refresh(metric)
        
        return metric
    
    def compute_institutional_metrics(
        self,
        metric_date: date = None,
        granularity: TimeGranularity = TimeGranularity.DAILY
    ) -> InstitutionalMetric:
        """Compute institution-wide metrics"""
        metric_date = metric_date or date.today()
        
        # Check existing
        existing = self.db.query(InstitutionalMetric).filter(
            and_(
                InstitutionalMetric.metric_date == metric_date,
                InstitutionalMetric.granularity == granularity
            )
        ).first()
        
        if existing:
            return existing
        
        # User counts
        total_users = self.db.query(func.count(User.id)).scalar() or 0
        
        student_count = self.db.query(func.count(User.id)).filter(
            User.role == UserRole.STUDENT
        ).scalar() or 0
        
        lecturer_count = self.db.query(func.count(User.id)).filter(
            User.role == UserRole.LECTURER
        ).scalar() or 0
        
        researcher_count = self.db.query(func.count(User.id)).filter(
            User.role == UserRole.RESEARCHER
        ).scalar() or 0
        
        admin_count = self.db.query(func.count(User.id)).filter(
            User.role == UserRole.ADMIN
        ).scalar() or 0
        
        # Course counts
        total_courses = self.db.query(func.count(Course.id)).scalar() or 0
        total_enrollments = self.db.query(func.count(Enrollment.id)).scalar() or 0
        
        # Research counts
        total_research = self.db.query(func.count(ResearchProject.id)).scalar() or 0
        
        # Collaboration counts
        active_rooms = self.db.query(func.count(CollaborationRoom.id)).filter(
            CollaborationRoom.status == "active"
        ).scalar() or 0
        
        total_messages = self.db.query(func.count(RoomMessage.id)).scalar() or 0
        
        # AI usage
        total_ai = self.db.query(func.count(AIInteraction.id)).scalar() or 0
        
        metric = InstitutionalMetric(
            metric_date=metric_date,
            granularity=granularity,
            total_users=total_users,
            student_count=student_count,
            lecturer_count=lecturer_count,
            researcher_count=researcher_count,
            admin_count=admin_count,
            total_courses=total_courses,
            total_enrollments=total_enrollments,
            total_research_projects=total_research,
            active_rooms=active_rooms,
            total_messages=total_messages,
            total_ai_interactions=total_ai
        )
        
        self.db.add(metric)
        self.db.commit()
        self.db.refresh(metric)
        
        return metric


class ReportingService:
    """
    Report generation service
    
    BRD: Export reports (PDF/CSV)
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.analytics = AnalyticsService(db)
    
    def generate_student_progress_report(
        self,
        user_id: int,
        generated_by: int,
        start_date: date = None,
        end_date: date = None,
        format: ReportFormat = ReportFormat.JSON
    ) -> Report:
        """Generate a student progress report"""
        start_date = start_date or (date.today() - timedelta(days=30))
        end_date = end_date or date.today()
        
        # Get user info
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("User not found")
        
        # Get metrics
        metrics = self.db.query(UserMetric).filter(
            and_(
                UserMetric.user_id == user_id,
                UserMetric.metric_date >= start_date,
                UserMetric.metric_date <= end_date
            )
        ).order_by(UserMetric.metric_date).all()
        
        # Get enrollments
        enrollments = self.db.query(Enrollment).filter(
            Enrollment.user_id == user_id
        ).all()
        
        # Build summary
        summary_data = {
            "user": {
                "id": user.id,
                "name": f"{user.first_name} {user.last_name}",
                "email": user.email,
                "role": user.role.value if user.role else None
            },
            "period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "courses": {
                "enrolled": len(enrollments),
                "completed": len([e for e in enrollments if e.status == "completed"]),
                "in_progress": len([e for e in enrollments if e.status == "active"])
            },
            "learning": {
                "total_study_time": sum(m.study_time_minutes or 0 for m in metrics),
                "sections_completed": sum(m.sections_completed or 0 for m in metrics),
                "quiz_attempts": sum(m.quiz_attempts or 0 for m in metrics),
                "avg_quiz_score": self._calc_avg([m.quiz_avg_score for m in metrics if m.quiz_avg_score])
            },
            "engagement": {
                "ai_interactions": sum(m.ai_interactions or 0 for m in metrics),
                "messages_sent": sum(m.messages_sent or 0 for m in metrics),
                "avg_engagement_score": self._calc_avg([m.engagement_score for m in metrics if m.engagement_score])
            },
            "daily_metrics": [
                {
                    "date": m.metric_date.isoformat(),
                    "study_time": m.study_time_minutes,
                    "sections": m.sections_completed,
                    "engagement": m.engagement_score
                }
                for m in metrics
            ]
        }
        
        # Create report record
        report = Report(
            generated_by=generated_by,
            title=f"Student Progress Report - {user.first_name} {user.last_name}",
            report_type=ReportType.STUDENT_PROGRESS,
            parameters={
                "user_id": user_id,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            },
            format=format,
            summary_data=summary_data,
            is_ready=True,
            completed_at=datetime.utcnow()
        )
        
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        
        return report
    
    def generate_course_analytics_report(
        self,
        course_id: int,
        generated_by: int,
        start_date: date = None,
        end_date: date = None
    ) -> Report:
        """Generate a course analytics report"""
        start_date = start_date or (date.today() - timedelta(days=30))
        end_date = end_date or date.today()
        
        course = self.db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise ValueError("Course not found")
        
        # Get course metrics
        metrics = self.db.query(CourseMetric).filter(
            and_(
                CourseMetric.course_id == course_id,
                CourseMetric.metric_date >= start_date,
                CourseMetric.metric_date <= end_date
            )
        ).order_by(CourseMetric.metric_date).all()
        
        # Build summary
        summary_data = {
            "course": {
                "id": course.id,
                "title": course.title,
                "status": course.status.value if course.status else None
            },
            "period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "enrollments": {
                "total": metrics[-1].total_enrollments if metrics else 0,
                "active": metrics[-1].active_learners if metrics else 0,
                "completions": metrics[-1].completions if metrics else 0
            },
            "performance": {
                "avg_completion_rate": self._calc_avg([m.avg_completion_rate for m in metrics if m.avg_completion_rate]),
                "avg_quiz_score": self._calc_avg([m.avg_quiz_score for m in metrics if m.avg_quiz_score])
            },
            "daily_metrics": [
                {
                    "date": m.metric_date.isoformat(),
                    "enrollments": m.total_enrollments,
                    "active": m.active_learners,
                    "completion_rate": m.avg_completion_rate
                }
                for m in metrics
            ]
        }
        
        report = Report(
            generated_by=generated_by,
            title=f"Course Analytics - {course.title}",
            report_type=ReportType.COURSE_ANALYTICS,
            parameters={
                "course_id": course_id,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            },
            format=ReportFormat.JSON,
            summary_data=summary_data,
            is_ready=True,
            completed_at=datetime.utcnow()
        )
        
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        
        return report
    
    def generate_institutional_report(
        self,
        generated_by: int,
        start_date: date = None,
        end_date: date = None
    ) -> Report:
        """Generate an institutional overview report"""
        start_date = start_date or (date.today() - timedelta(days=30))
        end_date = end_date or date.today()
        
        metrics = self.db.query(InstitutionalMetric).filter(
            and_(
                InstitutionalMetric.metric_date >= start_date,
                InstitutionalMetric.metric_date <= end_date
            )
        ).order_by(InstitutionalMetric.metric_date).all()
        
        latest = metrics[-1] if metrics else None
        
        summary_data = {
            "period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "users": {
                "total": latest.total_users if latest else 0,
                "students": latest.student_count if latest else 0,
                "lecturers": latest.lecturer_count if latest else 0,
                "researchers": latest.researcher_count if latest else 0,
                "admins": latest.admin_count if latest else 0
            },
            "learning": {
                "total_courses": latest.total_courses if latest else 0,
                "total_enrollments": latest.total_enrollments if latest else 0
            },
            "research": {
                "total_projects": latest.total_research_projects if latest else 0
            },
            "collaboration": {
                "active_rooms": latest.active_rooms if latest else 0,
                "total_messages": latest.total_messages if latest else 0
            },
            "ai_usage": {
                "total_interactions": latest.total_ai_interactions if latest else 0
            },
            "trends": [
                {
                    "date": m.metric_date.isoformat(),
                    "users": m.total_users,
                    "ai_interactions": m.total_ai_interactions
                }
                for m in metrics
            ]
        }
        
        report = Report(
            generated_by=generated_by,
            title="Institutional Analytics Report",
            report_type=ReportType.INSTITUTIONAL,
            parameters={
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            },
            format=ReportFormat.JSON,
            summary_data=summary_data,
            is_ready=True,
            completed_at=datetime.utcnow()
        )
        
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        
        return report
    
    def export_report_csv(self, report_id: int) -> str:
        """Export report data as CSV"""
        report = self.db.query(Report).filter(Report.id == report_id).first()
        if not report or not report.summary_data:
            raise ValueError("Report not found or has no data")
        
        output = io.StringIO()
        
        # Get daily metrics if available
        daily_metrics = report.summary_data.get("daily_metrics", [])
        
        if daily_metrics:
            writer = csv.DictWriter(output, fieldnames=daily_metrics[0].keys())
            writer.writeheader()
            writer.writerows(daily_metrics)
        else:
            # Flatten summary data
            flat_data = self._flatten_dict(report.summary_data)
            writer = csv.DictWriter(output, fieldnames=flat_data.keys())
            writer.writeheader()
            writer.writerow(flat_data)
        
        return output.getvalue()
    
    def _calc_avg(self, values: List) -> Optional[float]:
        """Calculate average of non-None values"""
        filtered = [v for v in values if v is not None]
        return sum(filtered) / len(filtered) if filtered else None
    
    def _flatten_dict(self, d: Dict, parent_key: str = '', sep: str = '_') -> Dict:
        """Flatten nested dictionary"""
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(self._flatten_dict(v, new_key, sep).items())
            elif isinstance(v, list):
                items.append((new_key, json.dumps(v)))
            else:
                items.append((new_key, v))
        return dict(items)


class StreakService:
    """
    Learning streak tracking
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def update_streak(self, user_id: int) -> LearningStreak:
        """Update user's learning streak"""
        today = date.today()
        
        streak = self.db.query(LearningStreak).filter(
            LearningStreak.user_id == user_id
        ).first()
        
        if not streak:
            streak = LearningStreak(
                user_id=user_id,
                current_streak=1,
                longest_streak=1,
                last_activity_date=today,
                streak_history=[]
            )
            self.db.add(streak)
        else:
            if streak.last_activity_date == today:
                # Already updated today
                pass
            elif streak.last_activity_date == today - timedelta(days=1):
                # Consecutive day - increment streak
                streak.current_streak += 1
                if streak.current_streak > streak.longest_streak:
                    streak.longest_streak = streak.current_streak
            else:
                # Streak broken - save to history and reset
                if streak.current_streak > 0:
                    history = streak.streak_history or []
                    history.append({
                        "end_date": streak.last_activity_date.isoformat(),
                        "length": streak.current_streak
                    })
                    streak.streak_history = history
                streak.current_streak = 1
            
            streak.last_activity_date = today
        
        self.db.commit()
        self.db.refresh(streak)
        
        return streak
    
    def get_streak(self, user_id: int) -> Optional[LearningStreak]:
        """Get user's current streak info"""
        return self.db.query(LearningStreak).filter(
            LearningStreak.user_id == user_id
        ).first()
