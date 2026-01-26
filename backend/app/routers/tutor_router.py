"""
AI Tutor Router

Provides endpoints for the AI-powered tutoring system including:
- Context-aware Q&A (RAG)
- Concept explanations
- Study guides
- Learning recommendations

BRD Requirements:
- AI coaching assistant (8.2)
- AI explanations and summaries (8.1)
- Personalized learning plans (8.2)
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel

from app.database import get_db
from app.models.user import User
from app.auth.auth_service import current_active_user
from app.ai.rag_service import rag_service
from app.ai.vector_store import course_vector_store
from app.services.recommendation_service import RecommendationService


router = APIRouter(prefix="/tutor", tags=["AI Tutor"])


# ==================== Schemas ====================

class QuestionRequest(BaseModel):
    question: str
    course_id: int
    section_id: Optional[int] = None
    explanation_level: str = "simple"  # simple, technical, examples
    include_citations: bool = True


class ConceptRequest(BaseModel):
    concept: str
    course_id: int
    level: str = "simple"


class StudyGuideRequest(BaseModel):
    course_id: int
    chapter_id: Optional[int] = None
    topics: Optional[List[str]] = None


class CompareRequest(BaseModel):
    concept_a: str
    concept_b: str
    course_id: int


class IndexContentRequest(BaseModel):
    course_id: int
    section_id: int
    chapter_id: int
    title: str
    content: str
    chapter_title: Optional[str] = ""


# ==================== RAG Endpoints ====================

@router.post("/ask")
async def ask_question(
    request: QuestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Ask a question with context-aware AI response
    
    Uses RAG (Retrieval Augmented Generation) to provide
    answers grounded in course content.
    
    Features:
    - Semantic search for relevant context
    - Multi-level explanations
    - Citation tracking
    - Hallucination detection
    """
    try:
        result = await rag_service.answer_question(
            question=request.question,
            course_id=request.course_id,
            section_id=request.section_id,
            explanation_level=request.explanation_level,
            include_citations=request.include_citations
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate answer: {str(e)}"
        )


@router.post("/ask/stream")
async def ask_question_stream(
    request: QuestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Stream an answer for real-time display
    
    Yields chunks of the response as they're generated
    for a better user experience.
    """
    async def generate():
        try:
            async for chunk in rag_service.stream_answer(
                question=request.question,
                course_id=request.course_id,
                section_id=request.section_id
            ):
                yield chunk
        except Exception as e:
            yield f"\n\n[Error: {str(e)}]"
    
    return StreamingResponse(
        generate(),
        media_type="text/plain"
    )


@router.post("/explain")
async def explain_concept(
    request: ConceptRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get an explanation of a concept
    
    Provides explanations at different levels:
    - simple: Beginner-friendly with analogies
    - technical: Detailed with proper terminology
    - examples: Focused on practical examples
    """
    try:
        result = await rag_service.explain_concept(
            concept=request.concept,
            course_id=request.course_id,
            level=request.level
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate explanation: {str(e)}"
        )


@router.post("/study-guide")
async def generate_study_guide(
    request: StudyGuideRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Generate a study guide for a course or chapter
    
    Includes:
    - Key concepts
    - Important terms
    - Review questions
    - Common misconceptions
    - Study tips
    """
    try:
        result = await rag_service.generate_study_guide(
            course_id=request.course_id,
            chapter_id=request.chapter_id,
            topics=request.topics
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate study guide: {str(e)}"
        )


@router.post("/compare")
async def compare_concepts(
    request: CompareRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Compare and contrast two concepts
    
    Provides:
    - Similarities
    - Differences
    - Relationships
    - When to use each
    """
    try:
        result = await rag_service.compare_concepts(
            concept_a=request.concept_a,
            concept_b=request.concept_b,
            course_id=request.course_id
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to compare concepts: {str(e)}"
        )


# ==================== Vector Store Management ====================

@router.post("/index/section")
async def index_section_content(
    request: IndexContentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Index a section's content for semantic search
    
    This enables the RAG system to find relevant content
    when answering questions.
    
    Admin/Lecturer only.
    """
    # Check permission (would use RBAC in production)
    if current_user.role.value not in ["admin", "lecturer", "super_admin"]:
        raise HTTPException(
            status_code=403,
            detail="Only instructors can index content"
        )
    
    try:
        course_vector_store.index_section(
            course_id=request.course_id,
            section_id=request.section_id,
            chapter_id=request.chapter_id,
            title=request.title,
            content=request.content,
            chapter_title=request.chapter_title or ""
        )
        
        return {
            "message": "Section indexed successfully",
            "section_id": request.section_id,
            "course_id": request.course_id
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to index content: {str(e)}"
        )


@router.get("/search/{course_id}")
async def search_course_content(
    course_id: int,
    query: str = Query(..., min_length=3),
    n_results: int = Query(5, ge=1, le=20),
    chapter_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Semantic search over course content
    
    Returns relevant content chunks based on meaning,
    not just keyword matching.
    """
    try:
        results = course_vector_store.search_course(
            course_id=course_id,
            query=query,
            n_results=n_results,
            chapter_id=chapter_id
        )
        
        return {
            "query": query,
            "course_id": course_id,
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


# ==================== Recommendations ====================

@router.get("/recommendations/next-steps/{course_id}")
async def get_next_learning_steps(
    course_id: int,
    limit: int = Query(3, ge=1, le=10),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get recommended next sections to study
    
    Based on:
    - Current progress
    - Learning sequence
    - Performance patterns
    """
    service = RecommendationService(db)
    
    recommendations = service.get_next_learning_steps(
        user_id=current_user.id,
        course_id=course_id,
        limit=limit
    )
    
    return {
        "course_id": course_id,
        "recommendations": recommendations
    }


@router.get("/recommendations/review/{course_id}")
async def get_review_recommendations(
    course_id: int,
    limit: int = Query(5, ge=1, le=10),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get sections recommended for review
    
    Based on:
    - Quiz performance
    - Time since last visit
    - Spaced repetition principles
    """
    service = RecommendationService(db)
    
    recommendations = service.get_review_recommendations(
        user_id=current_user.id,
        course_id=course_id,
        limit=limit
    )
    
    return {
        "course_id": course_id,
        "review_recommendations": recommendations
    }


@router.get("/recommendations/courses")
async def get_course_recommendations(
    limit: int = Query(5, ge=1, le=10),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get recommended courses
    
    Based on:
    - Completed courses
    - Learning interests
    - Similar learner patterns
    """
    service = RecommendationService(db)
    
    recommendations = service.get_course_recommendations(
        user_id=current_user.id,
        limit=limit
    )
    
    return {
        "recommendations": recommendations
    }


@router.get("/insights")
async def get_learning_insights(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get personalized learning insights
    
    Includes:
    - Progress statistics
    - Performance metrics
    - Difficulty preference
    - Strengths and areas for improvement
    """
    service = RecommendationService(db)
    
    insights = service.get_learning_insights(
        user_id=current_user.id
    )
    
    return insights


@router.get("/difficulty-preference")
async def get_difficulty_preference(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get recommended difficulty level based on performance
    """
    service = RecommendationService(db)
    
    preference = service.get_difficulty_preference(
        user_id=current_user.id
    )
    
    return preference
