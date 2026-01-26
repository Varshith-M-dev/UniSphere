"""
Course API Router

Provides endpoints for course management, TOC navigation, and content access
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from app.database import get_db
from app.models.user import User
from app.models.course import Course, Chapter, Section, CourseStatus, ContentType
from app.auth.auth_service import current_active_user
from app.middleware.rbac import require_lecturer_or_admin

router = APIRouter(prefix="/courses", tags=["courses"])


# Pydantic schemas
class SectionResponse(BaseModel):
    id: int
    title: str
    content_type: ContentType
    order: int
    estimated_duration: Optional[int]
    
    class Config:
        from_attributes = True


class ChapterResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    order: int
    sections: List[SectionResponse]
    
    class Config:
        from_attributes = True


class CourseResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: CourseStatus
    category: Optional[str]
    level: Optional[str]
    
    class Config:
        from_attributes = True


class TOCResponse(BaseModel):
    course: CourseResponse
    chapters: List[ChapterResponse]


# Endpoints
@router.get("/", response_model=List[CourseResponse])
async def list_courses(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """List all published courses (students) or all courses (lecturers/admins)"""
    query = db.query(Course)
    
    # Students see only published courses
    if current_user.role == "student":
        query = query.filter(Course.status == CourseStatus.PUBLISHED)
    
    courses = query.all()
    return courses


@router.get("/{course_id}", response_model=CourseResponse)
async def get_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """Get course details"""
    course = db.query(Course).filter(Course.id == course_id).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Check access permissions
    if course.status != CourseStatus.PUBLISHED and current_user.role == "student":
        raise HTTPException(status_code=403, detail="Course not accessible")
    
    return course


@router.get("/{course_id}/toc", response_model=TOCResponse)
async def get_course_toc(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get course Table of Contents (hierarchical structure)
    BRD Requirement: TOC-based course navigation
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Load chapters with sections
    chapters = db.query(Chapter).filter(
        Chapter.course_id == course_id
    ).order_by(Chapter.order).all()
    
    return {
        "course": course,
        "chapters": chapters
    }


@router.get("/{course_id}/sections/{section_id}")
async def get_section_content(
    course_id: int,
    section_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """Get section content for learning"""
    section = db.query(Section).join(Chapter).filter(
        Section.id == section_id,
        Chapter.course_id == course_id
    ).first()
    
    if not section:
        raise HTTPException(status_code=404, detail="Section not found")
    
    return {
        "id": section.id,
        "title": section.title,
        "content_type": section.content_type,
        "content_text": section.content_text,
        "content_url": section.content_url,
        "ai_summary": section.ai_summary,
        "estimated_duration": section.estimated_duration
    }


@router.post("/", response_model=CourseResponse)
async def create_course(
    title: str,
    description: Optional[str] = None,
    category: Optional[str] = None,
    level: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_lecturer_or_admin)
):
    """Create new course (lecturers and admins only)"""
    course = Course(
        title=title,
        description=description,
        instructor_id=current_user.id,
        category=category,
        level=level,
        status=CourseStatus.DRAFT
    )
    
    db.add(course)
    db.commit()
    db.refresh(course)
    
    return course
