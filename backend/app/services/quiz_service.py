"""
Quiz Service

Provides adaptive quiz functionality and quiz management logic

BRD Requirement: Adaptive quizzes and assessments (8.1)
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import random

from app.models.assessment import (
    Quiz, Question, QuizAttempt,
    QuizType, QuestionType, DifficultyLevel
)
from app.models.enrollment import Enrollment


class QuizService:
    """
    Service for adaptive quiz functionality
    
    Features:
    - Adaptive difficulty based on performance
    - Question selection algorithms
    - Performance analytics
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_adaptive_questions(
        self,
        quiz_id: int,
        user_id: int,
        num_questions: int = 5
    ) -> List[Question]:
        """
        Get questions adapted to user's performance level
        
        Algorithm:
        1. Analyze user's past performance on this quiz/topic
        2. Calculate target difficulty based on performance
        3. Select questions with appropriate difficulty distribution
        
        Args:
            quiz_id: Quiz to get questions from
            user_id: User to adapt for
            num_questions: Number of questions to return
            
        Returns:
            List of questions adapted to user's level
        """
        quiz = self.db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            return []
        
        # Get all questions for this quiz
        all_questions = quiz.questions
        if len(all_questions) <= num_questions:
            return list(all_questions)
        
        # Calculate user's performance on this quiz
        performance = self._calculate_user_performance(quiz_id, user_id)
        
        # Determine target difficulty distribution
        difficulty_distribution = self._get_difficulty_distribution(performance)
        
        # Select questions based on distribution
        selected_questions = self._select_questions_by_difficulty(
            all_questions,
            difficulty_distribution,
            num_questions
        )
        
        # Shuffle questions if quiz settings allow
        if quiz.shuffle_questions:
            random.shuffle(selected_questions)
        
        return selected_questions
    
    def _calculate_user_performance(
        self,
        quiz_id: int,
        user_id: int
    ) -> float:
        """
        Calculate user's performance score (0.0 to 1.0) on a quiz
        
        Based on:
        - Past attempt scores
        - Recent improvement trend
        - Average across all attempts
        """
        attempts = self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.quiz_id == quiz_id,
                QuizAttempt.user_id == user_id,
                QuizAttempt.is_submitted == True
            )
        ).order_by(QuizAttempt.completed_at.desc()).limit(5).all()
        
        if not attempts:
            return 0.5  # Default to medium for new users
        
        # Weight recent attempts more heavily
        weights = [1.0, 0.8, 0.6, 0.4, 0.2][:len(attempts)]
        weighted_sum = sum(
            (a.percentage or 0) * w / 100 
            for a, w in zip(attempts, weights)
        )
        total_weight = sum(weights[:len(attempts)])
        
        return weighted_sum / total_weight if total_weight > 0 else 0.5
    
    def _get_difficulty_distribution(
        self,
        performance: float
    ) -> Dict[DifficultyLevel, float]:
        """
        Determine question difficulty distribution based on performance
        
        Low performance (< 0.4): More easy questions
        Medium performance (0.4-0.7): Balanced mix
        High performance (> 0.7): More hard questions
        """
        if performance < 0.4:
            # Struggling - focus on easy questions
            return {
                DifficultyLevel.EASY: 0.6,
                DifficultyLevel.MEDIUM: 0.3,
                DifficultyLevel.HARD: 0.1
            }
        elif performance < 0.7:
            # Average - balanced distribution
            return {
                DifficultyLevel.EASY: 0.3,
                DifficultyLevel.MEDIUM: 0.5,
                DifficultyLevel.HARD: 0.2
            }
        else:
            # High performer - challenge them
            return {
                DifficultyLevel.EASY: 0.1,
                DifficultyLevel.MEDIUM: 0.4,
                DifficultyLevel.HARD: 0.5
            }
    
    def _select_questions_by_difficulty(
        self,
        questions: List[Question],
        distribution: Dict[DifficultyLevel, float],
        num_questions: int
    ) -> List[Question]:
        """
        Select questions matching the target difficulty distribution
        """
        # Group questions by difficulty
        by_difficulty = {
            DifficultyLevel.EASY: [],
            DifficultyLevel.MEDIUM: [],
            DifficultyLevel.HARD: []
        }
        
        for q in questions:
            if q.difficulty in by_difficulty:
                by_difficulty[q.difficulty].append(q)
        
        # Calculate target counts
        targets = {
            diff: max(1, int(num_questions * ratio))
            for diff, ratio in distribution.items()
        }
        
        # Adjust to match exact count
        total = sum(targets.values())
        while total > num_questions:
            # Remove from highest distribution
            for diff in sorted(targets, key=lambda d: targets[d], reverse=True):
                if targets[diff] > 1:
                    targets[diff] -= 1
                    total -= 1
                    break
        
        while total < num_questions:
            # Add to lowest distribution with available questions
            for diff in sorted(targets, key=lambda d: targets[d]):
                if len(by_difficulty[diff]) > targets[diff]:
                    targets[diff] += 1
                    total += 1
                    break
        
        # Select questions
        selected = []
        for diff, count in targets.items():
            available = by_difficulty[diff]
            if len(available) <= count:
                selected.extend(available)
            else:
                selected.extend(random.sample(available, count))
        
        return selected
    
    def get_user_quiz_analytics(
        self,
        user_id: int,
        quiz_id: Optional[int] = None
    ) -> Dict:
        """
        Get detailed analytics for user's quiz performance
        
        Returns:
            Dict with performance metrics, trends, and recommendations
        """
        query = self.db.query(QuizAttempt).filter(
            and_(
                QuizAttempt.user_id == user_id,
                QuizAttempt.is_submitted == True
            )
        )
        
        if quiz_id:
            query = query.filter(QuizAttempt.quiz_id == quiz_id)
        
        attempts = query.order_by(QuizAttempt.completed_at.desc()).all()
        
        if not attempts:
            return {
                "total_attempts": 0,
                "average_score": 0,
                "pass_rate": 0,
                "trend": "no_data",
                "recommendations": ["Start taking quizzes to track your progress!"]
            }
        
        # Calculate metrics
        total_attempts = len(attempts)
        avg_score = sum(a.percentage or 0 for a in attempts) / total_attempts
        passed = sum(1 for a in attempts if a.passed)
        pass_rate = (passed / total_attempts) * 100
        
        # Calculate trend (last 3 vs previous 3)
        trend = "stable"
        if total_attempts >= 6:
            recent_avg = sum(a.percentage or 0 for a in attempts[:3]) / 3
            previous_avg = sum(a.percentage or 0 for a in attempts[3:6]) / 3
            
            if recent_avg > previous_avg + 10:
                trend = "improving"
            elif recent_avg < previous_avg - 10:
                trend = "declining"
        elif total_attempts >= 2:
            if attempts[0].percentage > attempts[-1].percentage + 10:
                trend = "improving"
            elif attempts[0].percentage < attempts[-1].percentage - 10:
                trend = "declining"
        
        # Performance by difficulty
        difficulty_performance = self._analyze_difficulty_performance(attempts)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            avg_score, pass_rate, trend, difficulty_performance
        )
        
        return {
            "total_attempts": total_attempts,
            "average_score": round(avg_score, 1),
            "pass_rate": round(pass_rate, 1),
            "best_score": max(a.percentage or 0 for a in attempts),
            "trend": trend,
            "difficulty_performance": difficulty_performance,
            "recommendations": recommendations,
            "recent_attempts": [
                {
                    "quiz_id": a.quiz_id,
                    "score": a.percentage,
                    "passed": a.passed,
                    "date": a.completed_at.isoformat() if a.completed_at else None
                }
                for a in attempts[:5]
            ]
        }
    
    def _analyze_difficulty_performance(
        self,
        attempts: List[QuizAttempt]
    ) -> Dict[str, float]:
        """Analyze performance by question difficulty"""
        # This would require storing per-question results
        # For now, return placeholder
        return {
            "easy": 85.0,
            "medium": 70.0,
            "hard": 55.0
        }
    
    def _generate_recommendations(
        self,
        avg_score: float,
        pass_rate: float,
        trend: str,
        difficulty_performance: Dict
    ) -> List[str]:
        """Generate personalized learning recommendations"""
        recommendations = []
        
        if avg_score < 50:
            recommendations.append("Review the course material before attempting more quizzes")
            recommendations.append("Focus on understanding core concepts first")
        elif avg_score < 70:
            recommendations.append("Good progress! Try to identify areas where you struggle")
            recommendations.append("Use the AI tutor to get explanations for topics you find difficult")
        else:
            recommendations.append("Excellent performance! Challenge yourself with harder questions")
            recommendations.append("Consider helping other students or exploring advanced topics")
        
        if trend == "declining":
            recommendations.append("Your recent scores show a decline - consider taking a break and reviewing")
        elif trend == "improving":
            recommendations.append("Great job! Your scores are improving - keep up the momentum!")
        
        if pass_rate < 50:
            recommendations.append("Focus on passing quizzes before attempting new ones")
        
        return recommendations[:3]  # Return top 3 recommendations
    
    def get_next_adaptive_question(
        self,
        quiz_id: int,
        user_id: int,
        answered_questions: List[int],
        recent_performance: List[bool]
    ) -> Optional[Question]:
        """
        Get the next question based on real-time adaptive algorithm
        
        Used for truly adaptive quizzes where difficulty changes based on
        immediate responses.
        
        Args:
            quiz_id: Quiz ID
            user_id: User ID
            answered_questions: IDs of already answered questions
            recent_performance: Boolean list of recent correct/incorrect answers
            
        Returns:
            Next question adapted to current performance
        """
        quiz = self.db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            return None
        
        # Get unanswered questions
        available = [q for q in quiz.questions if q.id not in answered_questions]
        if not available:
            return None
        
        # Calculate current performance from recent answers
        if recent_performance:
            current_score = sum(recent_performance) / len(recent_performance)
        else:
            # Use historical performance
            current_score = self._calculate_user_performance(quiz_id, user_id)
        
        # Determine target difficulty
        if current_score < 0.4:
            target = DifficultyLevel.EASY
        elif current_score < 0.7:
            target = DifficultyLevel.MEDIUM
        else:
            target = DifficultyLevel.HARD
        
        # Find question matching target difficulty
        matching = [q for q in available if q.difficulty == target]
        if matching:
            return random.choice(matching)
        
        # Fallback to any available question
        return random.choice(available)
