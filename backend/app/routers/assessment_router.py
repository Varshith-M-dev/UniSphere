"""
Assessment API Router

Provides endpoints for:
- Quiz management (CRUD)
- Question management
- Quiz attempts and submissions
- Results and feedback

BRD Requirements: 8.1 Adaptive quizzes and assessments
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.database import get_db
from app.models.user import User, UserRole
from app.models.course import Chapter, Section
from app.models.enrollment import Enrollment, EnrollmentStatus
from app.models.assessment import (
    Quiz, Question, QuizAttempt, 
    QuizType, QuestionType, DifficultyLevel
)
from app.auth.auth_service import current_active_user
from app.middleware.rbac import require_lecturer_or_admin

router = APIRouter(prefix="/assessment", tags=["Assessment"])


# ==================== Pydantic Schemas ====================

class OptionSchema(BaseModel):
    id: str
    text: str


class QuestionCreate(BaseModel):
    question_text: str
    question_type: QuestionType = QuestionType.MULTIPLE_CHOICE
    difficulty: DifficultyLevel = DifficultyLevel.MEDIUM
    options: Optional[List[OptionSchema]] = None
    correct_answer: str | List[str]
    explanation: Optional[str] = None
    points: int = 1


class QuestionResponse(BaseModel):
    id: int
    question_text: str
    question_type: QuestionType
    difficulty: DifficultyLevel
    options: Optional[List[dict]] = None
    points: int
    order: int
    
    class Config:
        from_attributes = True


class QuestionWithAnswer(QuestionResponse):
    correct_answer: str | List[str]
    explanation: Optional[str]


class QuizCreate(BaseModel):
    section_id: int
    title: str
    description: Optional[str] = None
    quiz_type: QuizType = QuizType.PRACTICE
    passing_score: int = 70
    time_limit_minutes: Optional[int] = None
    max_attempts: int = 3
    shuffle_questions: bool = True
    show_correct_answers: bool = True


class QuizResponse(BaseModel):
    id: int
    section_id: int
    title: str
    description: Optional[str]
    quiz_type: QuizType
    passing_score: int
    time_limit_minutes: Optional[int]
    max_attempts: int
    question_count: int = 0
    
    class Config:
        from_attributes = True


class QuizDetail(QuizResponse):
    questions: List[QuestionResponse] = []
    shuffle_questions: bool
    show_correct_answers: bool


class AttemptStart(BaseModel):
    quiz_id: int


class AttemptSubmit(BaseModel):
    answers: dict  # {question_id: answer}


class AttemptResponse(BaseModel):
    id: int
    quiz_id: int
    attempt_number: int
    started_at: datetime
    completed_at: Optional[datetime]
    is_submitted: bool
    score: Optional[int]
    max_score: Optional[int]
    percentage: Optional[float]
    passed: Optional[bool]
    
    class Config:
        from_attributes = True


class AttemptResult(AttemptResponse):
    answers: dict
    question_results: List[dict] = []  # Per-question results with feedback
    ai_feedback: Optional[str]


# ==================== Quiz Management (Lecturer/Admin) ====================

@router.post("/quizzes", response_model=QuizResponse)
async def create_quiz(
    quiz_data: QuizCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_lecturer_or_admin)
):
    """
    Create a new quiz for a section
    
    Lecturers and Admins only
    """
    # Verify section exists
    section = db.query(Section).filter(Section.id == quiz_data.section_id).first()
    if not section:
        raise HTTPException(status_code=404, detail="Section not found")
    
    quiz = Quiz(
        section_id=quiz_data.section_id,
        title=quiz_data.title,
        description=quiz_data.description,
        quiz_type=quiz_data.quiz_type,
        passing_score=quiz_data.passing_score,
        time_limit_minutes=quiz_data.time_limit_minutes,
        max_attempts=quiz_data.max_attempts,
        shuffle_questions=quiz_data.shuffle_questions,
        show_correct_answers=quiz_data.show_correct_answers
    )
    
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    
    return QuizResponse(
        id=quiz.id,
        section_id=quiz.section_id,
        title=quiz.title,
        description=quiz.description,
        quiz_type=quiz.quiz_type,
        passing_score=quiz.passing_score,
        time_limit_minutes=quiz.time_limit_minutes,
        max_attempts=quiz.max_attempts,
        question_count=0
    )


@router.post("/quizzes/{quiz_id}/questions", response_model=QuestionWithAnswer)
async def add_question(
    quiz_id: int,
    question_data: QuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_lecturer_or_admin)
):
    """
    Add a question to a quiz
    """
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    # Get next order number
    max_order = db.query(Question).filter(
        Question.quiz_id == quiz_id
    ).count()
    
    question = Question(
        quiz_id=quiz_id,
        question_text=question_data.question_text,
        question_type=question_data.question_type,
        difficulty=question_data.difficulty,
        options=[opt.dict() for opt in question_data.options] if question_data.options else None,
        correct_answer=question_data.correct_answer,
        explanation=question_data.explanation,
        points=question_data.points,
        order=max_order
    )
    
    db.add(question)
    db.commit()
    db.refresh(question)
    
    return question


@router.get("/quizzes/{quiz_id}/edit", response_model=QuizDetail)
async def get_quiz_for_edit(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_lecturer_or_admin)
):
    """
    Get quiz with all questions including answers (for editing)
    
    Lecturers and Admins only
    """
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    return QuizDetail(
        id=quiz.id,
        section_id=quiz.section_id,
        title=quiz.title,
        description=quiz.description,
        quiz_type=quiz.quiz_type,
        passing_score=quiz.passing_score,
        time_limit_minutes=quiz.time_limit_minutes,
        max_attempts=quiz.max_attempts,
        shuffle_questions=quiz.shuffle_questions,
        show_correct_answers=quiz.show_correct_answers,
        question_count=len(quiz.questions),
        questions=[QuestionWithAnswer(
            id=q.id,
            question_text=q.question_text,
            question_type=q.question_type,
            difficulty=q.difficulty,
            options=q.options,
            correct_answer=q.correct_answer,
            explanation=q.explanation,
            points=q.points,
            order=q.order
        ) for q in quiz.questions]
    )


# ==================== Quiz Access (Students) ====================

@router.get("/sections/{section_id}/quizzes", response_model=List[QuizResponse])
async def list_section_quizzes(
    section_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    List all quizzes for a section
    """
    quizzes = db.query(Quiz).filter(Quiz.section_id == section_id).all()
    
    result = []
    for quiz in quizzes:
        result.append(QuizResponse(
            id=quiz.id,
            section_id=quiz.section_id,
            title=quiz.title,
            description=quiz.description,
            quiz_type=quiz.quiz_type,
            passing_score=quiz.passing_score,
            time_limit_minutes=quiz.time_limit_minutes,
            max_attempts=quiz.max_attempts,
            question_count=len(quiz.questions)
        ))
    
    return result


@router.get("/quizzes/{quiz_id}", response_model=QuizDetail)
async def get_quiz(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get quiz with questions (without answers) for taking
    """
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    # Build questions without correct answers
    questions = [QuestionResponse(
        id=q.id,
        question_text=q.question_text,
        question_type=q.question_type,
        difficulty=q.difficulty,
        options=q.options,
        points=q.points,
        order=q.order
    ) for q in sorted(quiz.questions, key=lambda x: x.order)]
    
    return QuizDetail(
        id=quiz.id,
        section_id=quiz.section_id,
        title=quiz.title,
        description=quiz.description,
        quiz_type=quiz.quiz_type,
        passing_score=quiz.passing_score,
        time_limit_minutes=quiz.time_limit_minutes,
        max_attempts=quiz.max_attempts,
        shuffle_questions=quiz.shuffle_questions,
        show_correct_answers=quiz.show_correct_answers,
        question_count=len(quiz.questions),
        questions=questions
    )


# ==================== Quiz Attempts ====================

@router.post("/attempts/start", response_model=AttemptResponse)
async def start_quiz_attempt(
    attempt_data: AttemptStart,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Start a new quiz attempt
    """
    quiz = db.query(Quiz).filter(Quiz.id == attempt_data.quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    # Check existing attempts
    existing_attempts = db.query(QuizAttempt).filter(
        and_(
            QuizAttempt.quiz_id == attempt_data.quiz_id,
            QuizAttempt.user_id == current_user.id
        )
    ).count()
    
    if quiz.max_attempts and existing_attempts >= quiz.max_attempts:
        raise HTTPException(
            status_code=400, 
            detail=f"Maximum attempts ({quiz.max_attempts}) reached"
        )
    
    # Check for incomplete attempt
    incomplete = db.query(QuizAttempt).filter(
        and_(
            QuizAttempt.quiz_id == attempt_data.quiz_id,
            QuizAttempt.user_id == current_user.id,
            QuizAttempt.is_submitted == False
        )
    ).first()
    
    if incomplete:
        # Return existing incomplete attempt
        return incomplete
    
    # Create new attempt
    attempt = QuizAttempt(
        quiz_id=attempt_data.quiz_id,
        user_id=current_user.id,
        attempt_number=existing_attempts + 1,
        answers={}
    )
    
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    
    return attempt


@router.put("/attempts/{attempt_id}/answer")
async def save_answer(
    attempt_id: int,
    question_id: int,
    answer: str | List[str],
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Save answer for a question (auto-save)
    """
    attempt = db.query(QuizAttempt).filter(
        and_(
            QuizAttempt.id == attempt_id,
            QuizAttempt.user_id == current_user.id,
            QuizAttempt.is_submitted == False
        )
    ).first()
    
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found or already submitted")
    
    # Update answers
    if attempt.answers is None:
        attempt.answers = {}
    
    attempt.answers[str(question_id)] = answer
    
    db.commit()
    
    return {"message": "Answer saved", "question_id": question_id}


@router.post("/attempts/{attempt_id}/submit", response_model=AttemptResult)
async def submit_quiz_attempt(
    attempt_id: int,
    submission: AttemptSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Submit quiz attempt for grading
    """
    attempt = db.query(QuizAttempt).filter(
        and_(
            QuizAttempt.id == attempt_id,
            QuizAttempt.user_id == current_user.id
        )
    ).first()
    
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found")
    
    if attempt.is_submitted:
        raise HTTPException(status_code=400, detail="Attempt already submitted")
    
    # Save final answers
    attempt.answers = submission.answers
    
    # Get quiz and questions
    quiz = db.query(Quiz).filter(Quiz.id == attempt.quiz_id).first()
    questions = quiz.questions
    
    # Calculate score
    attempt.calculate_score(questions)
    
    # Mark as submitted
    attempt.is_submitted = True
    attempt.completed_at = datetime.utcnow()
    attempt.time_spent_seconds = int(
        (attempt.completed_at - attempt.started_at).total_seconds()
    )
    
    db.commit()
    db.refresh(attempt)
    
    # Build question results
    question_results = []
    for question in questions:
        user_answer = attempt.answers.get(str(question.id))
        is_correct = False
        
        if user_answer is not None:
            if isinstance(question.correct_answer, list):
                is_correct = set(user_answer) == set(question.correct_answer)
            else:
                is_correct = str(user_answer).lower() == str(question.correct_answer).lower()
        
        result = {
            "question_id": question.id,
            "user_answer": user_answer,
            "is_correct": is_correct,
            "points_earned": question.points if is_correct else 0,
            "points_possible": question.points
        }
        
        # Include correct answer and explanation if quiz allows
        if quiz.show_correct_answers:
            result["correct_answer"] = question.correct_answer
            result["explanation"] = question.explanation
        
        question_results.append(result)
    
    return AttemptResult(
        id=attempt.id,
        quiz_id=attempt.quiz_id,
        attempt_number=attempt.attempt_number,
        started_at=attempt.started_at,
        completed_at=attempt.completed_at,
        is_submitted=attempt.is_submitted,
        score=attempt.score,
        max_score=attempt.max_score,
        percentage=attempt.percentage,
        passed=attempt.passed,
        answers=attempt.answers,
        question_results=question_results,
        ai_feedback=attempt.ai_feedback
    )


@router.get("/attempts/{attempt_id}/results", response_model=AttemptResult)
async def get_attempt_results(
    attempt_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get results of a submitted attempt
    """
    attempt = db.query(QuizAttempt).filter(
        and_(
            QuizAttempt.id == attempt_id,
            QuizAttempt.user_id == current_user.id,
            QuizAttempt.is_submitted == True
        )
    ).first()
    
    if not attempt:
        raise HTTPException(status_code=404, detail="Submitted attempt not found")
    
    quiz = db.query(Quiz).filter(Quiz.id == attempt.quiz_id).first()
    questions = quiz.questions
    
    # Build question results
    question_results = []
    for question in questions:
        user_answer = attempt.answers.get(str(question.id)) if attempt.answers else None
        is_correct = False
        
        if user_answer is not None:
            if isinstance(question.correct_answer, list):
                is_correct = set(user_answer) == set(question.correct_answer)
            else:
                is_correct = str(user_answer).lower() == str(question.correct_answer).lower()
        
        result = {
            "question_id": question.id,
            "question_text": question.question_text,
            "user_answer": user_answer,
            "is_correct": is_correct,
            "points_earned": question.points if is_correct else 0,
            "points_possible": question.points
        }
        
        if quiz.show_correct_answers:
            result["correct_answer"] = question.correct_answer
            result["explanation"] = question.explanation
        
        question_results.append(result)
    
    return AttemptResult(
        id=attempt.id,
        quiz_id=attempt.quiz_id,
        attempt_number=attempt.attempt_number,
        started_at=attempt.started_at,
        completed_at=attempt.completed_at,
        is_submitted=attempt.is_submitted,
        score=attempt.score,
        max_score=attempt.max_score,
        percentage=attempt.percentage,
        passed=attempt.passed,
        answers=attempt.answers or {},
        question_results=question_results,
        ai_feedback=attempt.ai_feedback
    )


@router.get("/my-attempts", response_model=List[AttemptResponse])
async def get_my_attempts(
    quiz_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get all quiz attempts for current user
    """
    query = db.query(QuizAttempt).filter(
        QuizAttempt.user_id == current_user.id
    )
    
    if quiz_id:
        query = query.filter(QuizAttempt.quiz_id == quiz_id)
    
    attempts = query.order_by(QuizAttempt.started_at.desc()).all()
    
    return attempts


# ==================== Adaptive Quiz Endpoints ====================

@router.get("/quizzes/{quiz_id}/adaptive")
async def get_adaptive_quiz(
    quiz_id: int,
    num_questions: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get quiz questions adapted to user's performance level
    
    BRD Requirement: Adaptive quizzes
    
    The algorithm selects questions based on the user's historical 
    performance, choosing more easy questions for struggling students
    and more challenging questions for high performers.
    """
    from app.services.quiz_service import QuizService
    
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    service = QuizService(db)
    questions = service.get_adaptive_questions(
        quiz_id=quiz_id,
        user_id=current_user.id,
        num_questions=num_questions
    )
    
    # Build response without answers
    return {
        "quiz_id": quiz_id,
        "title": quiz.title,
        "description": quiz.description,
        "time_limit_minutes": quiz.time_limit_minutes,
        "questions": [
            {
                "id": q.id,
                "question_text": q.question_text,
                "question_type": q.question_type,
                "difficulty": q.difficulty,
                "options": q.options,
                "points": q.points
            }
            for q in questions
        ],
        "total_questions": len(questions),
        "adapted_for_performance": True
    }


@router.get("/analytics/my-performance")
async def get_my_quiz_analytics(
    quiz_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get detailed analytics of quiz performance
    
    Includes:
    - Overall statistics
    - Performance trends
    - Personalized recommendations
    """
    from app.services.quiz_service import QuizService
    
    service = QuizService(db)
    analytics = service.get_user_quiz_analytics(
        user_id=current_user.id,
        quiz_id=quiz_id
    )
    
    return analytics


@router.post("/quizzes/{quiz_id}/adaptive/next-question")
async def get_next_adaptive_question(
    quiz_id: int,
    answered_questions: List[int] = [],
    recent_correct: List[bool] = [],
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get the next question in a truly adaptive quiz
    
    This endpoint is used for real-time adaptive quizzes where
    the difficulty of the next question depends on the user's
    performance on recent questions.
    
    Args:
        quiz_id: Quiz ID
        answered_questions: List of already answered question IDs
        recent_correct: List of booleans indicating if recent answers were correct
    """
    from app.services.quiz_service import QuizService
    
    service = QuizService(db)
    question = service.get_next_adaptive_question(
        quiz_id=quiz_id,
        user_id=current_user.id,
        answered_questions=answered_questions,
        recent_performance=recent_correct
    )
    
    if not question:
        return {"message": "No more questions available", "completed": True}
    
    return {
        "completed": False,
        "question": {
            "id": question.id,
            "question_text": question.question_text,
            "question_type": question.question_type,
            "difficulty": question.difficulty,
            "options": question.options,
            "points": question.points
        }
    }
