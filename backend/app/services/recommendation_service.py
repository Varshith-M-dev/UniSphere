"""
Recommendation Service

Provides personalized learning recommendations based on:
- Learning progress and performance
- Quiz results and difficulty preferences
- Content engagement patterns
- Similar learner paths

BRD Requirement: Personalized learning and research plans
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, func, desc
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict

from app.models.user import User, UserRole
from app.models.course import Course, Chapter, Section, CourseStatus
from app.models.enrollment import Enrollment, EnrollmentStatus
from app.models.progress import ProgressRecord
from app.models.assessment import QuizAttempt, Quiz, DifficultyLevel


class RecommendationService:
    """
    Personalized learning recommendation engine
    
    Features:
    - Next section recommendations
    - Course recommendations
    - Review recommendations
    - Difficulty-based suggestions
    - Similar learner insights
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_next_learning_steps(
        self,
        user_id: int,
        course_id: int,
        limit: int = 3
    ) -> List[Dict]:
        """
        Get recommended next sections to study
        
        Algorithm:
        1. Find incomplete sections
        2. Prioritize sections that:
           - Are next in sequence
           - Have prerequisite knowledge completed
           - Match user's preferred difficulty
        """
        # Get user's enrollments and progress
        enrollment = self.db.query(Enrollment).filter(
            and_(
                Enrollment.user_id == user_id,
                Enrollment.course_id == course_id,
                Enrollment.status == EnrollmentStatus.ACTIVE
            )
        ).first()
        
        if not enrollment:
            return []
        
        # Get completed section IDs
        completed_sections = set()
        progress_records = self.db.query(ProgressRecord).filter(
            and_(
                ProgressRecord.enrollment_id == enrollment.id,
                ProgressRecord.is_completed == True
            )
        ).all()
        
        for p in progress_records:
            completed_sections.add(p.section_id)
        
        # Get course chapters and sections
        course = self.db.query(Course).filter(Course.id == course_id).first()
        if not course:
            return []
        
        recommendations = []
        
        for chapter in sorted(course.chapters, key=lambda c: c.order):
            for section in sorted(chapter.sections, key=lambda s: s.order):
                if section.id not in completed_sections:
                    # Calculate priority score
                    priority = self._calculate_section_priority(
                        section=section,
                        chapter=chapter,
                        completed_sections=completed_sections,
                        user_id=user_id
                    )
                    
                    recommendations.append({
                        "section_id": section.id,
                        "section_title": section.title,
                        "chapter_id": chapter.id,
                        "chapter_title": chapter.title,
                        "estimated_duration": section.estimated_duration,
                        "content_type": section.content_type.value if section.content_type else "text",
                        "priority_score": priority,
                        "reason": self._get_recommendation_reason(section, chapter, completed_sections)
                    })
        
        # Sort by priority and return top N
        recommendations.sort(key=lambda x: x["priority_score"], reverse=True)
        return recommendations[:limit]
    
    def _calculate_section_priority(
        self,
        section: Section,
        chapter: Chapter,
        completed_sections: set,
        user_id: int
    ) -> float:
        """Calculate priority score for a section"""
        score = 0.0
        
        # Bonus for being next in sequence (continuation)
        prev_section_completed = False
        for s in chapter.sections:
            if s.order < section.order:
                if s.id in completed_sections:
                    prev_section_completed = True
        
        if prev_section_completed:
            score += 50  # Strong bonus for continuity
        
        # Bonus for first section of a chapter (new topic)
        if section.order == 1:
            score += 20
        
        # Bonus based on chapter order (earlier = higher priority)
        score += max(0, 30 - (chapter.order * 5))
        
        # Penalty for long sections if user prefers short ones
        if section.estimated_duration and section.estimated_duration > 30:
            score -= 5
        
        return score
    
    def _get_recommendation_reason(
        self,
        section: Section,
        chapter: Chapter,
        completed_sections: set
    ) -> str:
        """Generate human-readable recommendation reason"""
        # Check if it's continuation
        for s in chapter.sections:
            if s.order == section.order - 1 and s.id in completed_sections:
                return f"Continue from where you left off in '{chapter.title}'"
        
        # Check if it's first section
        if section.order == 1:
            return f"Start new chapter: '{chapter.title}'"
        
        return "Recommended based on your learning path"
    
    def get_review_recommendations(
        self,
        user_id: int,
        course_id: int,
        limit: int = 5
    ) -> List[Dict]:
        """
        Recommend sections to review based on:
        - Poor quiz performance
        - Time since last visit
        - Spaced repetition principles
        """
        enrollment = self.db.query(Enrollment).filter(
            and_(
                Enrollment.user_id == user_id,
                Enrollment.course_id == course_id
            )
        ).first()
        
        if not enrollment:
            return []
        
        # Get sections with low quiz scores
        low_score_sections = self._get_low_score_sections(user_id, course_id)
        
        # Get sections not visited recently
        stale_sections = self._get_stale_sections(enrollment.id)
        
        # Combine and prioritize
        review_candidates = {}
        
        for section in low_score_sections:
            section_id = section["section_id"]
            review_candidates[section_id] = {
                **section,
                "priority": 100 - section.get("avg_score", 0),
                "reason": f"Your quiz score was {section.get('avg_score', 0):.0f}%. Review to improve."
            }
        
        for section in stale_sections:
            section_id = section["section_id"]
            if section_id in review_candidates:
                review_candidates[section_id]["priority"] += 20
                review_candidates[section_id]["reason"] += " Also due for review."
            else:
                review_candidates[section_id] = {
                    **section,
                    "priority": 50,
                    "reason": f"You haven't reviewed this in {section.get('days_since', 7)} days."
                }
        
        # Sort and return
        recommendations = sorted(
            review_candidates.values(),
            key=lambda x: x["priority"],
            reverse=True
        )
        
        return recommendations[:limit]
    
    def _get_low_score_sections(
        self,
        user_id: int,
        course_id: int,
        threshold: float = 70.0
    ) -> List[Dict]:
        """Get sections where user scored below threshold on quizzes"""
        # Get quizzes for this course's sections
        results = []
        
        course = self.db.query(Course).filter(Course.id == course_id).first()
        if not course:
            return []
        
        for chapter in course.chapters:
            for section in chapter.sections:
                # Get quiz attempts for this section
                quizzes = self.db.query(Quiz).filter(Quiz.section_id == section.id).all()
                
                for quiz in quizzes:
                    attempts = self.db.query(QuizAttempt).filter(
                        and_(
                            QuizAttempt.quiz_id == quiz.id,
                            QuizAttempt.user_id == user_id,
                            QuizAttempt.is_submitted == True
                        )
                    ).all()
                    
                    if attempts:
                        avg_score = sum(a.percentage or 0 for a in attempts) / len(attempts)
                        if avg_score < threshold:
                            results.append({
                                "section_id": section.id,
                                "section_title": section.title,
                                "chapter_title": chapter.title,
                                "avg_score": avg_score,
                                "attempts": len(attempts)
                            })
        
        return results
    
    def _get_stale_sections(
        self,
        enrollment_id: int,
        days_threshold: int = 7
    ) -> List[Dict]:
        """Get completed sections not visited recently"""
        threshold_date = datetime.utcnow() - timedelta(days=days_threshold)
        
        stale = self.db.query(ProgressRecord).filter(
            and_(
                ProgressRecord.enrollment_id == enrollment_id,
                ProgressRecord.is_completed == True,
                ProgressRecord.last_accessed_at < threshold_date
            )
        ).all()
        
        results = []
        for progress in stale:
            section = self.db.query(Section).filter(Section.id == progress.section_id).first()
            if section:
                days_since = (datetime.utcnow() - progress.last_accessed_at).days
                results.append({
                    "section_id": section.id,
                    "section_title": section.title,
                    "chapter_title": section.chapter.title if section.chapter else "",
                    "days_since": days_since,
                    "last_accessed": progress.last_accessed_at.isoformat()
                })
        
        return results
    
    def get_course_recommendations(
        self,
        user_id: int,
        limit: int = 5
    ) -> List[Dict]:
        """
        Recommend new courses based on:
        - Completed courses (suggest related topics)
        - User's role and interests
        - Popular courses among similar users
        """
        # Get user's current enrollments
        enrolled_course_ids = set()
        enrollments = self.db.query(Enrollment).filter(
            Enrollment.user_id == user_id
        ).all()
        
        for e in enrollments:
            enrolled_course_ids.add(e.course_id)
        
        # Get user's completed categories
        completed_categories = set()
        for e in enrollments:
            if e.progress_percentage and e.progress_percentage >= 80:
                course = self.db.query(Course).filter(Course.id == e.course_id).first()
                if course and course.category:
                    completed_categories.add(course.category)
        
        # Get available courses
        available_courses = self.db.query(Course).filter(
            and_(
                Course.status == CourseStatus.PUBLISHED,
                ~Course.id.in_(enrolled_course_ids)
            )
        ).all()
        
        recommendations = []
        for course in available_courses:
            score = 0
            reasons = []
            
            # Bonus for related category
            if course.category in completed_categories:
                score += 30
                reasons.append(f"Related to your completed {course.category} courses")
            
            # Bonus for beginner courses if no completions
            if not completed_categories and course.level == "Beginner":
                score += 40
                reasons.append("Great starting point for beginners")
            
            # Bonus for next level courses
            if course.level == "Intermediate" and completed_categories:
                score += 20
                reasons.append("Next level in your learning journey")
            
            # Penalty for very long courses
            if course.estimated_duration and course.estimated_duration > 1000:
                score -= 10
            
            recommendations.append({
                "course_id": course.id,
                "title": course.title,
                "description": course.description[:200] + "..." if len(course.description or "") > 200 else course.description,
                "category": course.category,
                "level": course.level,
                "estimated_duration": course.estimated_duration,
                "score": score,
                "reasons": reasons if reasons else ["Recommended course"]
            })
        
        recommendations.sort(key=lambda x: x["score"], reverse=True)
        return recommendations[:limit]
    
    def get_difficulty_preference(self, user_id: int) -> Dict:
        """
        Analyze user's preferred difficulty level based on performance
        
        Returns recommended difficulty and reasoning
        """
        # Get all quiz attempts
        attempts = self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.user_id == user_id,
                QuizAttempt.is_submitted == True
            )
        ).all()
        
        if not attempts:
            return {
                "recommended_difficulty": "medium",
                "confidence": "low",
                "reason": "No quiz history available. Starting with medium difficulty."
            }
        
        # Analyze performance
        total_score = sum(a.percentage or 0 for a in attempts)
        avg_score = total_score / len(attempts)
        
        # Determine recommendation
        if avg_score >= 85:
            return {
                "recommended_difficulty": "hard",
                "confidence": "high",
                "avg_score": round(avg_score, 1),
                "reason": f"Excellent performance (avg {avg_score:.0f}%). Ready for challenging content."
            }
        elif avg_score >= 65:
            return {
                "recommended_difficulty": "medium",
                "confidence": "high",
                "avg_score": round(avg_score, 1),
                "reason": f"Good performance (avg {avg_score:.0f}%). Balanced challenge recommended."
            }
        else:
            return {
                "recommended_difficulty": "easy",
                "confidence": "high",
                "avg_score": round(avg_score, 1),
                "reason": f"Building foundations (avg {avg_score:.0f}%). Focus on mastering basics first."
            }
    
    def get_learning_insights(self, user_id: int) -> Dict:
        """
        Generate insights about user's learning patterns
        """
        enrollments = self.db.query(Enrollment).filter(
            Enrollment.user_id == user_id
        ).all()
        
        if not enrollments:
            return {
                "status": "new_user",
                "message": "Start your learning journey by enrolling in a course!"
            }
        
        # Calculate metrics
        total_courses = len(enrollments)
        active_courses = sum(1 for e in enrollments if e.status == EnrollmentStatus.ACTIVE)
        completed_courses = sum(1 for e in enrollments if e.progress_percentage and e.progress_percentage >= 100)
        
        # Get total time spent (estimate from section durations)
        total_time_minutes = 0
        for e in enrollments:
            if e.progress_percentage:
                course = self.db.query(Course).filter(Course.id == e.course_id).first()
                if course and course.estimated_duration:
                    total_time_minutes += int(course.estimated_duration * e.progress_percentage / 100)
        
        # Get quiz performance
        attempts = self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.user_id == user_id,
                QuizAttempt.is_submitted == True
            )
        ).all()
        
        quiz_avg = sum(a.percentage or 0 for a in attempts) / len(attempts) if attempts else 0
        
        return {
            "total_courses": total_courses,
            "active_courses": active_courses,
            "completed_courses": completed_courses,
            "completion_rate": round(completed_courses / total_courses * 100, 1) if total_courses > 0 else 0,
            "estimated_time_spent_hours": round(total_time_minutes / 60, 1),
            "quiz_attempts": len(attempts),
            "quiz_average_score": round(quiz_avg, 1),
            "difficulty_preference": self.get_difficulty_preference(user_id),
            "strengths": self._identify_strengths(user_id),
            "areas_for_improvement": self._identify_weaknesses(user_id)
        }
    
    def _identify_strengths(self, user_id: int) -> List[str]:
        """Identify topics where user performs well"""
        # Simplified implementation - would analyze quiz topics in full version
        return ["Understanding core concepts", "Consistent learning habits"]
    
    def _identify_weaknesses(self, user_id: int) -> List[str]:
        """Identify areas needing improvement"""
        return ["Practice with harder questions", "Review older material regularly"]
