"""
Assessment models for quizzes and evaluations

BRD Requirement: Adaptive quizzes and assessments (8.1)
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text, Boolean, Float, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class QuizType(str, enum.Enum):
    """Types of quizzes"""
    PRACTICE = "practice"           # Self-paced practice quiz
    GRADED = "graded"               # Counts towards grade
    DIAGNOSTIC = "diagnostic"       # Pre-assessment to gauge level
    ADAPTIVE = "adaptive"           # AI-adaptive difficulty


class QuestionType(str, enum.Enum):
    """Question types supported"""
    MULTIPLE_CHOICE = "multiple_choice"
    MULTIPLE_SELECT = "multiple_select"  # Multiple correct answers
    TRUE_FALSE = "true_false"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"                       # AI-graded
    FILL_BLANK = "fill_blank"


class DifficultyLevel(str, enum.Enum):
    """Question difficulty levels"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class Quiz(Base):
    """
    Quiz/assessment container
    
    BRD Requirement: Adaptive quizzes and assessments
    """
    __tablename__ = "quizzes"
    
    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False, index=True)
    
    # Quiz details
    title = Column(String(200), nullable=False)
    description = Column(Text)
    quiz_type = Column(Enum(QuizType), default=QuizType.PRACTICE, nullable=False)
    
    # Settings
    passing_score = Column(Integer, default=70)  # Percentage
    time_limit_minutes = Column(Integer)  # None = no limit
    max_attempts = Column(Integer, default=3)  # None = unlimited
    shuffle_questions = Column(Boolean, default=True)
    show_correct_answers = Column(Boolean, default=True)  # After completion
    
    # AI generation metadata
    is_ai_generated = Column(Boolean, default=False)
    ai_generation_prompt = Column(Text)  # Stored for regeneration
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    questions = relationship("Question", back_populates="quiz", cascade="all, delete-orphan", order_by="Question.order")
    attempts = relationship("QuizAttempt", back_populates="quiz", cascade="all, delete-orphan")
    # section = relationship("Section", back_populates="quizzes")
    
    def __repr__(self):
        return f"<Quiz(id={self.id}, title='{self.title}', type='{self.quiz_type}')>"


class Question(Base):
    """
    Individual quiz question
    """
    __tablename__ = "questions"
    
    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False, index=True)
    
    # Question content
    question_text = Column(Text, nullable=False)
    question_type = Column(Enum(QuestionType), default=QuestionType.MULTIPLE_CHOICE, nullable=False)
    difficulty = Column(Enum(DifficultyLevel), default=DifficultyLevel.MEDIUM, nullable=False)
    
    # Options stored as JSON array
    # For multiple choice: [{"id": "a", "text": "Option A"}, ...]
    options = Column(JSON)
    
    # Correct answer(s)
    # For multiple choice: "a" or ["a", "c"] for multiple select
    correct_answer = Column(JSON, nullable=False)
    
    # Explanation shown after answering
    explanation = Column(Text)
    
    # Scoring
    points = Column(Integer, default=1)
    
    # Ordering
    order = Column(Integer, default=0)
    
    # AI generation metadata
    is_ai_generated = Column(Boolean, default=False)
    source_context = Column(Text)  # Context used to generate question
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    quiz = relationship("Quiz", back_populates="questions")
    
    def __repr__(self):
        return f"<Question(id={self.id}, type='{self.question_type}', difficulty='{self.difficulty}')>"


class QuizAttempt(Base):
    """
    Student's attempt at a quiz
    """
    __tablename__ = "quiz_attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Attempt tracking
    attempt_number = Column(Integer, default=1)
    
    # Answers stored as JSON
    # {"question_id": "user_answer", ...}
    answers = Column(JSON)
    
    # Scoring
    score = Column(Integer)  # Points earned
    max_score = Column(Integer)  # Total possible points
    percentage = Column(Float)
    passed = Column(Boolean)
    
    # Timing
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime)
    time_spent_seconds = Column(Integer)
    
    # Status
    is_submitted = Column(Boolean, default=False)
    
    # AI feedback (for essay questions)
    ai_feedback = Column(Text)
    
    # Relationships
    quiz = relationship("Quiz", back_populates="attempts")
    # user = relationship("User", back_populates="quiz_attempts")
    
    def __repr__(self):
        return f"<QuizAttempt(id={self.id}, quiz_id={self.quiz_id}, score={self.score})>"
    
    def calculate_score(self, questions: list):
        """Calculate score based on answers and questions"""
        if not self.answers:
            return
        
        total_points = 0
        earned_points = 0
        
        for question in questions:
            total_points += question.points
            user_answer = self.answers.get(str(question.id))
            
            if user_answer is not None:
                # Handle different question types
                if isinstance(question.correct_answer, list):
                    # Multiple select - check if arrays match
                    if set(user_answer) == set(question.correct_answer):
                        earned_points += question.points
                else:
                    # Single answer
                    if str(user_answer).lower() == str(question.correct_answer).lower():
                        earned_points += question.points
        
        self.score = earned_points
        self.max_score = total_points
        self.percentage = (earned_points / total_points * 100) if total_points > 0 else 0
        self.passed = self.percentage >= self.quiz.passing_score if self.quiz else False

