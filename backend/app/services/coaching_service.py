"""
Coaching Service

Provides AI coaching functionality and goal management

BRD Requirements:
- AI coaching assistant (8.2)
- Goal setting and progress tracking (8.2)
- Personalized learning plans
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Dict, Optional, AsyncIterator
from datetime import datetime, timedelta
import json

from app.models.coaching import (
    CoachingGoal, GoalMilestone, GoalStatus, GoalPriority,
    CoachingSession, SessionType, SessionStatus,
    AICoachMessage, MentorProfile, MentorAssignment
)
from app.models.user import User
from app.models.enrollment import Enrollment
from app.models.progress import ProgressRecord
from app.ai.llm_service import LLMService
from app.config import settings


class AICoachService:
    """
    AI-powered coaching assistant
    
    Features:
    - Personalized coaching conversations
    - Goal recommendations
    - Progress analysis
    - Motivational support
    - Study planning assistance
    """
    
    def __init__(self, db: Session):
        self.db = db
        self._llm = None
    
    @property
    def llm(self):
        """Lazy initialization of LLM service"""
        if self._llm is None:
            self._llm = LLMService()
        return self._llm
    
    async def chat(
        self,
        user_id: int,
        message: str,
        session_id: Optional[int] = None,
        context_type: Optional[str] = None,
        context_id: Optional[int] = None
    ) -> Dict:
        """
        Process a coaching chat message and generate response
        
        Args:
            user_id: Student user ID
            message: User's message
            session_id: Existing session ID (or creates new)
            context_type: "goal", "course", or None
            context_id: ID of related goal/course
            
        Returns:
            Dict with response and session info
        """
        # Get or create session
        session = self._get_or_create_session(user_id, session_id)
        
        # Get conversation history
        history = self._get_conversation_history(session.id)
        
        # Get user context
        user_context = self._build_user_context(user_id, context_type, context_id)
        
        # Generate AI response
        system_prompt = self._get_coach_system_prompt(user_context)
        
        # Build messages for context
        messages_context = self._format_history_for_prompt(history)
        
        user_prompt = f"""{messages_context}

Current message from student: {message}

Respond as their AI coach. Be supportive, encouraging, and helpful."""
        
        # Generate response
        response = await self.llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt
        )
        
        # Save messages
        self._save_message(session.id, "user", message, context_type, context_id)
        self._save_message(session.id, "assistant", response, context_type, context_id)
        
        return {
            "session_id": session.id,
            "response": response,
            "context": {
                "type": context_type,
                "id": context_id
            }
        }
    
    async def stream_chat(
        self,
        user_id: int,
        message: str,
        session_id: Optional[int] = None
    ) -> AsyncIterator[str]:
        """
        Stream coaching response for real-time display
        """
        session = self._get_or_create_session(user_id, session_id)
        history = self._get_conversation_history(session.id)
        user_context = self._build_user_context(user_id)
        
        system_prompt = self._get_coach_system_prompt(user_context)
        messages_context = self._format_history_for_prompt(history)
        
        user_prompt = f"""{messages_context}

Student: {message}

Coach:"""
        
        # Save user message first
        self._save_message(session.id, "user", message)
        
        # Stream and collect response
        full_response = ""
        async for chunk in self.llm.stream_generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt
        ):
            full_response += chunk
            yield chunk
        
        # Save assistant response
        self._save_message(session.id, "assistant", full_response)
    
    def _get_or_create_session(
        self,
        user_id: int,
        session_id: Optional[int] = None
    ) -> CoachingSession:
        """Get existing session or create new AI chat session"""
        if session_id:
            session = self.db.query(CoachingSession).filter(
                and_(
                    CoachingSession.id == session_id,
                    CoachingSession.student_id == user_id
                )
            ).first()
            if session:
                return session
        
        # Create new session
        session = CoachingSession(
            student_id=user_id,
            session_type=SessionType.AI_CHAT,
            status=SessionStatus.IN_PROGRESS,
            title=f"AI Coaching - {datetime.utcnow().strftime('%Y-%m-%d')}",
            started_at=datetime.utcnow()
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        return session
    
    def _get_conversation_history(
        self,
        session_id: int,
        limit: int = 10
    ) -> List[AICoachMessage]:
        """Get recent conversation history"""
        return self.db.query(AICoachMessage).filter(
            AICoachMessage.session_id == session_id
        ).order_by(AICoachMessage.created_at.desc()).limit(limit).all()[::-1]
    
    def _build_user_context(
        self,
        user_id: int,
        context_type: Optional[str] = None,
        context_id: Optional[int] = None
    ) -> Dict:
        """Build context about the user for personalized coaching"""
        user = self.db.query(User).filter(User.id == user_id).first()
        
        context = {
            "name": f"{user.first_name} {user.last_name}" if user else "Student",
            "role": user.role.value if user else "student"
        }
        
        # Get active goals
        goals = self.db.query(CoachingGoal).filter(
            and_(
                CoachingGoal.user_id == user_id,
                CoachingGoal.status == GoalStatus.ACTIVE
            )
        ).limit(5).all()
        
        context["active_goals"] = [
            {"title": g.title, "progress": g.progress_percentage, "target_date": g.target_date.isoformat() if g.target_date else None}
            for g in goals
        ]
        
        # Get enrollment progress
        enrollments = self.db.query(Enrollment).filter(
            Enrollment.user_id == user_id
        ).limit(5).all()
        
        context["courses"] = [
            {"course_id": e.course_id, "progress": e.completion_percentage}
            for e in enrollments
        ]
        
        # Add specific context if provided
        if context_type == "goal" and context_id:
            goal = self.db.query(CoachingGoal).filter(CoachingGoal.id == context_id).first()
            if goal:
                context["current_goal"] = {
                    "title": goal.title,
                    "description": goal.description,
                    "progress": goal.progress_percentage,
                    "milestones": [
                        {"title": m.title, "completed": m.is_completed}
                        for m in goal.milestones
                    ]
                }
        
        return context
    
    def _get_coach_system_prompt(self, user_context: Dict) -> str:
        """Generate system prompt for AI coach"""
        goals_info = ""
        if user_context.get("active_goals"):
            goals_info = "\n".join([
                f"- {g['title']} ({g['progress']}% complete)"
                for g in user_context["active_goals"]
            ])
        
        return f"""You are an AI learning coach for UniSphere AI, an academic platform.

Your role is to:
1. Provide supportive, encouraging guidance
2. Help students set and achieve learning goals
3. Offer study strategies and time management advice
4. Celebrate progress and maintain motivation
5. Identify when students might be struggling

Student Profile:
- Name: {user_context.get('name', 'Student')}
- Role: {user_context.get('role', 'student')}

Active Goals:
{goals_info if goals_info else "No active goals yet"}

Guidelines:
- Be warm, supportive, and encouraging
- Ask clarifying questions when needed
- Provide actionable advice
- Reference their goals and progress when relevant
- Suggest breaking down large tasks into smaller steps
- Celebrate small wins and progress
- If they seem stressed, acknowledge their feelings first
- Keep responses concise but helpful (2-3 paragraphs max)"""

    def _format_history_for_prompt(self, history: List[AICoachMessage]) -> str:
        """Format conversation history for prompt context"""
        if not history:
            return "This is the start of the conversation."
        
        formatted = "Previous conversation:\n"
        for msg in history[-6:]:  # Last 6 messages
            role = "Student" if msg.role == "user" else "Coach"
            formatted += f"{role}: {msg.content[:500]}\n"
        
        return formatted
    
    def _save_message(
        self,
        session_id: int,
        role: str,
        content: str,
        context_type: Optional[str] = None,
        context_id: Optional[int] = None
    ):
        """Save message to database"""
        message = AICoachMessage(
            session_id=session_id,
            role=role,
            content=content,
            context_type=context_type,
            context_id=context_id
        )
        self.db.add(message)
        self.db.commit()
    
    async def get_goal_recommendations(self, user_id: int) -> List[Dict]:
        """
        Generate AI recommendations for new goals
        
        Based on:
        - Current courses
        - Learning progress
        - Common goal patterns
        """
        user_context = self._build_user_context(user_id)
        
        prompt = f"""Based on this student's profile, suggest 3 learning goals they should consider:

Current courses progress: {user_context.get('courses', [])}
Active goals: {user_context.get('active_goals', [])}

Provide 3 specific, achievable goal suggestions with:
1. Goal title
2. Brief description
3. Suggested timeline
4. Why this goal would benefit them

Format as JSON array."""
        
        response = await self.llm.generate(
            system_prompt="You are a learning coach generating goal recommendations. Return valid JSON.",
            user_prompt=prompt
        )
        
        # Try to parse JSON response
        try:
            # Find JSON in response
            import re
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        # Fallback recommendations
        return [
            {
                "title": "Complete Current Course",
                "description": "Focus on finishing your enrolled courses with strong comprehension",
                "timeline": "4 weeks",
                "benefit": "Build a solid foundation before moving to advanced topics"
            },
            {
                "title": "Daily Learning Habit",
                "description": "Study for at least 30 minutes every day",
                "timeline": "Ongoing",
                "benefit": "Consistent practice leads to better retention"
            },
            {
                "title": "Practice with Quizzes",
                "description": "Complete all section quizzes with 80%+ score",
                "timeline": "2 weeks",
                "benefit": "Active recall strengthens learning"
            }
        ]


class GoalService:
    """
    Goal management service
    
    Handles CRUD operations and progress tracking for goals
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_goal(
        self,
        user_id: int,
        title: str,
        description: Optional[str] = None,
        category: Optional[str] = None,
        target_date: Optional[datetime] = None,
        course_id: Optional[int] = None,
        milestones: Optional[List[Dict]] = None
    ) -> CoachingGoal:
        """Create a new coaching goal"""
        goal = CoachingGoal(
            user_id=user_id,
            title=title,
            description=description,
            category=category,
            target_date=target_date,
            course_id=course_id,
            status=GoalStatus.ACTIVE,
            started_at=datetime.utcnow()
        )
        
        self.db.add(goal)
        self.db.flush()
        
        # Add milestones if provided
        if milestones:
            for i, m in enumerate(milestones):
                milestone = GoalMilestone(
                    goal_id=goal.id,
                    title=m.get("title", f"Milestone {i+1}"),
                    description=m.get("description"),
                    order=i + 1,
                    target_date=m.get("target_date")
                )
                self.db.add(milestone)
        
        self.db.commit()
        self.db.refresh(goal)
        
        return goal
    
    def get_user_goals(
        self,
        user_id: int,
        status: Optional[GoalStatus] = None,
        include_completed: bool = False
    ) -> List[CoachingGoal]:
        """Get all goals for a user"""
        query = self.db.query(CoachingGoal).filter(
            CoachingGoal.user_id == user_id
        )
        
        if status:
            query = query.filter(CoachingGoal.status == status)
        elif not include_completed:
            query = query.filter(
                CoachingGoal.status.in_([GoalStatus.ACTIVE, GoalStatus.DRAFT, GoalStatus.PAUSED])
            )
        
        return query.order_by(CoachingGoal.created_at.desc()).all()
    
    def update_goal_progress(
        self,
        goal_id: int,
        user_id: int,
        progress: Optional[int] = None
    ) -> CoachingGoal:
        """Update goal progress, auto-calculating from milestones if not provided"""
        goal = self.db.query(CoachingGoal).filter(
            and_(
                CoachingGoal.id == goal_id,
                CoachingGoal.user_id == user_id
            )
        ).first()
        
        if not goal:
            raise ValueError("Goal not found")
        
        if progress is not None:
            goal.progress_percentage = min(100, max(0, progress))
        elif goal.milestones:
            # Calculate from milestones
            completed = sum(1 for m in goal.milestones if m.is_completed)
            total = len(goal.milestones)
            goal.progress_percentage = int((completed / total) * 100) if total > 0 else 0
        
        # Check if completed
        if goal.progress_percentage >= 100:
            goal.status = GoalStatus.COMPLETED
            goal.completed_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(goal)
        
        return goal
    
    def complete_milestone(
        self,
        milestone_id: int,
        user_id: int,
        evidence_notes: Optional[str] = None
    ) -> GoalMilestone:
        """Mark a milestone as completed"""
        milestone = self.db.query(GoalMilestone).join(CoachingGoal).filter(
            and_(
                GoalMilestone.id == milestone_id,
                CoachingGoal.user_id == user_id
            )
        ).first()
        
        if not milestone:
            raise ValueError("Milestone not found")
        
        milestone.is_completed = True
        milestone.completed_at = datetime.utcnow()
        if evidence_notes:
            milestone.evidence_notes = evidence_notes
        
        self.db.commit()
        
        # Update goal progress
        self.update_goal_progress(milestone.goal_id, user_id)
        
        self.db.refresh(milestone)
        return milestone
    
    def get_goal_stats(self, user_id: int) -> Dict:
        """Get goal statistics for a user"""
        goals = self.db.query(CoachingGoal).filter(
            CoachingGoal.user_id == user_id
        ).all()
        
        total = len(goals)
        completed = sum(1 for g in goals if g.status == GoalStatus.COMPLETED)
        active = sum(1 for g in goals if g.status == GoalStatus.ACTIVE)
        
        # Average progress of active goals
        active_goals = [g for g in goals if g.status == GoalStatus.ACTIVE]
        avg_progress = sum(g.progress_percentage for g in active_goals) / len(active_goals) if active_goals else 0
        
        return {
            "total_goals": total,
            "completed": completed,
            "active": active,
            "completion_rate": round((completed / total) * 100, 1) if total > 0 else 0,
            "average_progress": round(avg_progress, 1)
        }
