"""
AI API Router

Provides endpoints for AI tutor, explanations, and AI-generated content
"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
import json

from app.database import get_db
from app.models.user import User
from app.models.course import Section, Chapter
from app.models.assessment import Quiz, Question, QuestionType, DifficultyLevel
from app.auth.auth_service import current_active_user
from app.middleware.rbac import require_lecturer_or_admin
from app.config import settings
from app.ethics_agent import EthicsAgent

router = APIRouter(prefix="/ai", tags=["AI"])


# Schemas
class ExplainRequest(BaseModel):
    query: str
    course_id: Optional[int] = None
    level: str = "simple"  # simple, technical, examples
    context: Optional[str] = None


class AIResponse(BaseModel):
    content: str
    metadata: dict


class QuizGenerateRequest(BaseModel):
    content: str
    num_questions: int = 5
    difficulty: str = "medium"
    topic: Optional[str] = None
    section_id: Optional[int] = None  # If provided, creates quiz in DB


class GeneratedQuestionSchema(BaseModel):
    question_text: str
    question_type: str
    difficulty: str
    options: Optional[List[dict]] = None
    correct_answer: str | List[str]
    explanation: str


# Initialize ethics agent (always available)
ethics_agent = EthicsAgent()


def get_llm_service():
    """Lazy initialization of LLM service"""
    from app.ai.llm_service import LLMService
    try:
        return LLMService()
    except ValueError as e:
        raise HTTPException(
            status_code=503,
            detail=f"AI service not configured: {str(e)}"
        )


@router.post("/tutor/explain")
async def ai_tutor_explain(
    request: ExplainRequest,
    current_user: User = Depends(current_active_user)
):
    """
    AI Tutor with multi-level explanations
    BRD Requirement: AI explanations (Simple / Technical / Examples)
    """
    # Ethics pre-check
    pre_check = ethics_agent.pre_check(request.query, current_user.id)
    
    if not pre_check["safe"]:
        raise HTTPException(
            status_code=400,
            detail=f"Query flagged: {', '.join(pre_check['warnings'])}"
        )
    
    llm_service = get_llm_service()
    
    # TODO: Retrieve context from vector DB based on course_id
    context = request.context or ""
    
    # Stream AI response
    async def generate():
        full_response = ""
        
        try:
            async for chunk in llm_service.get_explanation(
                query=request.query,
                context=context,
                level=request.level
            ):
                full_response += chunk
                # Send chunk
                yield f"data: {json.dumps({'chunk': chunk, 'done': False})}\n\n"
            
            # Ethics post-check
            post_check = ethics_agent.post_check(full_response, context, request.query)
            
            # Send metadata
            yield f"data: {json.dumps({'metadata': post_check, 'done': True})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e), 'done': True})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@router.post("/generate-summary")
async def generate_summary(
    content: str,
    max_length: int = 200,
    current_user: User = Depends(current_active_user)
):
    """
    Generate AI summary for course content
    BRD Requirement: AI-generated summaries
    """
    llm_service = get_llm_service()
    
    try:
        summary = await llm_service.generate_summary(content, max_length)
        
        # Post-check
        post_check = ethics_agent.post_check(summary, content)
        
        return {
            "summary": summary,
            "metadata": post_check
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summary generation failed: {str(e)}")


@router.post("/generate-quiz")
async def generate_quiz(
    request: QuizGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_lecturer_or_admin)
):
    """
    AI-powered quiz generation from content
    
    BRD Requirement: AI-generated assessments
    
    Generates quiz questions using LLM and optionally saves to database.
    """
    from app.ai.quiz_generator import AIQuizGenerator
    
    # Map difficulty string to enum
    difficulty_map = {
        "easy": DifficultyLevel.EASY,
        "medium": DifficultyLevel.MEDIUM,
        "hard": DifficultyLevel.HARD
    }
    difficulty = difficulty_map.get(request.difficulty.lower(), DifficultyLevel.MEDIUM)
    
    # Generate questions
    generator = AIQuizGenerator()
    result = await generator.generate_quiz(
        content=request.content,
        num_questions=request.num_questions,
        difficulty=difficulty,
        topic=request.topic
    )
    
    if not result.success:
        raise HTTPException(status_code=500, detail=result.error)
    
    # If section_id provided, save quiz to database
    quiz_id = None
    if request.section_id:
        section = db.query(Section).filter(Section.id == request.section_id).first()
        if not section:
            raise HTTPException(status_code=404, detail="Section not found")
        
        # Create quiz
        quiz = Quiz(
            section_id=request.section_id,
            title=f"AI Generated Quiz - {request.topic or 'General'}",
            description=f"Auto-generated quiz with {len(result.questions)} questions",
            quiz_type="practice",
            passing_score=70,
            is_ai_generated=True,
            ai_generation_prompt=request.content[:500]  # Store truncated prompt
        )
        db.add(quiz)
        db.flush()  # Get quiz ID
        
        # Add questions
        for i, q in enumerate(result.questions):
            question = Question(
                quiz_id=quiz.id,
                question_text=q.question_text,
                question_type=q.question_type,
                difficulty=q.difficulty,
                options=q.options,
                correct_answer=q.correct_answer,
                explanation=q.explanation,
                points=1,
                order=i,
                is_ai_generated=True
            )
            db.add(question)
        
        db.commit()
        quiz_id = quiz.id
    
    return {
        "success": True,
        "quiz_id": quiz_id,
        "questions": [q.dict() for q in result.questions],
        "metadata": result.metadata
    }


@router.get("/health")
async def ai_health():
    """Check AI service health"""
    # Check if AI is configured
    ai_configured = bool(settings.ANTHROPIC_API_KEY or settings.OPENAI_API_KEY)
    
    return {
        "status": "operational" if ai_configured else "not_configured",
        "provider": settings.AI_PROVIDER,
        "model": settings.AI_MODEL,
        "quiz_generation_enabled": settings.ENABLE_AI_QUIZ_GENERATION
    }
