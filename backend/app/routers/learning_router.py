"""
Learning Module API Router

Provides endpoints for:
- Course browsing and enrollment
- TOC-based navigation
- Content access
- AI explanations

BRD Requirements: 8.1 Remote Learning Module
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.course import Course, Chapter, Section, CourseStatus, ContentType
from app.models.enrollment import Enrollment, EnrollmentStatus
from app.models.progress import ProgressRecord
from app.auth.auth_service import current_active_user

router = APIRouter(prefix="/learning", tags=["Learning"])


# ==================== Pydantic Schemas ====================

class SectionBrief(BaseModel):
    id: int
    title: str
    content_type: ContentType
    order: int
    estimated_duration: Optional[int] = None
    is_completed: bool = False
    
    class Config:
        from_attributes = True


class ChapterTOC(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    order: int
    sections: List[SectionBrief] = []
    
    class Config:
        from_attributes = True


class CourseBrief(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    category: Optional[str] = None
    level: Optional[str] = None
    estimated_duration: Optional[int] = None
    instructor_name: Optional[str] = None
    is_enrolled: bool = False
    progress_percentage: int = 0
    
    class Config:
        from_attributes = True


class CourseDetail(CourseBrief):
    chapters: List[ChapterTOC] = []


class EnrollmentCreate(BaseModel):
    course_id: int


class EnrollmentResponse(BaseModel):
    id: int
    course_id: int
    status: EnrollmentStatus
    enrolled_at: datetime
    completion_percentage: int
    
    class Config:
        from_attributes = True


class SectionContent(BaseModel):
    id: int
    title: str
    content_type: ContentType
    content_text: Optional[str] = None
    content_url: Optional[str] = None
    ai_summary: Optional[str] = None
    estimated_duration: Optional[int] = None
    is_completed: bool = False
    progress_percentage: int = 0
    user_notes: Optional[str] = None
    
    class Config:
        from_attributes = True


# ==================== Course Browsing ====================

@router.get("/courses", response_model=List[CourseBrief])
async def list_courses(
    category: Optional[str] = None,
    level: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    List all published courses with optional filtering
    
    - Students see only published courses
    - Lecturers/Admins see all courses
    """
    query = db.query(Course)
    
    # Students only see published courses
    if current_user.role.value == "student":
        query = query.filter(Course.status == CourseStatus.PUBLISHED)
    
    # Apply filters
    if category:
        query = query.filter(Course.category == category)
    if level:
        query = query.filter(Course.level == level)
    if search:
        query = query.filter(Course.title.ilike(f"%{search}%"))
    
    courses = query.offset(skip).limit(limit).all()
    
    # Get user's enrollments
    enrollments = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id
    ).all()
    enrolled_courses = {e.course_id: e for e in enrollments}
    
    # Build response
    result = []
    for course in courses:
        enrollment = enrolled_courses.get(course.id)
        result.append(CourseBrief(
            id=course.id,
            title=course.title,
            description=course.description,
            category=course.category,
            level=course.level,
            estimated_duration=course.estimated_duration,
            is_enrolled=enrollment is not None,
            progress_percentage=enrollment.completion_percentage if enrollment else 0
        ))
    
    return result


@router.get("/courses/{course_id}", response_model=CourseDetail)
async def get_course_detail(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get course details with full TOC structure
    
    BRD Requirement: TOC-based course navigation
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Check access
    if course.status != CourseStatus.PUBLISHED and current_user.role.value == "student":
        raise HTTPException(status_code=403, detail="Course not accessible")
    
    # Get enrollment and progress
    enrollment = db.query(Enrollment).filter(
        and_(Enrollment.user_id == current_user.id, Enrollment.course_id == course_id)
    ).first()
    
    # Get progress records if enrolled
    progress_by_section = {}
    if enrollment:
        progress_records = db.query(ProgressRecord).filter(
            ProgressRecord.enrollment_id == enrollment.id
        ).all()
        progress_by_section = {p.section_id: p for p in progress_records}
    
    # Build TOC with chapters and sections
    chapters = db.query(Chapter).filter(
        Chapter.course_id == course_id,
        Chapter.parent_chapter_id == None  # Top-level chapters
    ).order_by(Chapter.order).all()
    
    chapters_toc = []
    for chapter in chapters:
        sections_list = []
        for section in sorted(chapter.sections, key=lambda s: s.order):
            progress = progress_by_section.get(section.id)
            sections_list.append(SectionBrief(
                id=section.id,
                title=section.title,
                content_type=section.content_type,
                order=section.order,
                estimated_duration=section.estimated_duration,
                is_completed=progress.is_completed if progress else False
            ))
        
        chapters_toc.append(ChapterTOC(
            id=chapter.id,
            title=chapter.title,
            description=chapter.description,
            order=chapter.order,
            sections=sections_list
        ))
    
    return CourseDetail(
        id=course.id,
        title=course.title,
        description=course.description,
        category=course.category,
        level=course.level,
        estimated_duration=course.estimated_duration,
        is_enrolled=enrollment is not None,
        progress_percentage=enrollment.completion_percentage if enrollment else 0,
        chapters=chapters_toc
    )


# ==================== Enrollment ====================

@router.post("/enroll", response_model=EnrollmentResponse)
async def enroll_in_course(
    enrollment_data: EnrollmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Enroll current user in a course
    """
    # Check course exists and is published
    course = db.query(Course).filter(Course.id == enrollment_data.course_id).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    if course.status != CourseStatus.PUBLISHED:
        raise HTTPException(status_code=400, detail="Course is not available for enrollment")
    
    # Check if already enrolled
    existing = db.query(Enrollment).filter(
        and_(
            Enrollment.user_id == current_user.id,
            Enrollment.course_id == enrollment_data.course_id
        )
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled in this course")
    
    # Create enrollment
    enrollment = Enrollment(
        user_id=current_user.id,
        course_id=enrollment_data.course_id,
        status=EnrollmentStatus.ACTIVE
    )
    
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    
    return enrollment


@router.get("/my-courses", response_model=List[EnrollmentResponse])
async def get_my_enrollments(
    status: Optional[EnrollmentStatus] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get current user's enrolled courses
    """
    query = db.query(Enrollment).filter(Enrollment.user_id == current_user.id)
    
    if status:
        query = query.filter(Enrollment.status == status)
    
    enrollments = query.all()
    return enrollments


# ==================== Content Access ====================

@router.get("/courses/{course_id}/sections/{section_id}", response_model=SectionContent)
async def get_section_content(
    course_id: int,
    section_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get section content for learning
    
    Requires enrollment in the course
    """
    # Verify enrollment
    enrollment = db.query(Enrollment).filter(
        and_(
            Enrollment.user_id == current_user.id,
            Enrollment.course_id == course_id,
            Enrollment.status == EnrollmentStatus.ACTIVE
        )
    ).first()
    
    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled in this course")
    
    # Get section
    section = db.query(Section).join(Chapter).filter(
        and_(Section.id == section_id, Chapter.course_id == course_id)
    ).first()
    
    if not section:
        raise HTTPException(status_code=404, detail="Section not found")
    
    # Get or create progress record
    progress = db.query(ProgressRecord).filter(
        and_(
            ProgressRecord.enrollment_id == enrollment.id,
            ProgressRecord.section_id == section_id
        )
    ).first()
    
    if not progress:
        progress = ProgressRecord(
            enrollment_id=enrollment.id,
            section_id=section_id,
            first_accessed_at=datetime.utcnow()
        )
        db.add(progress)
    
    # Update access time
    progress.last_accessed_at = datetime.utcnow()
    
    # Update enrollment last accessed
    enrollment.last_accessed_at = datetime.utcnow()
    if not enrollment.started_at:
        enrollment.started_at = datetime.utcnow()
    
    db.commit()
    db.refresh(progress)
    
    return SectionContent(
        id=section.id,
        title=section.title,
        content_type=section.content_type,
        content_text=section.content_text,
        content_url=section.content_url,
        ai_summary=section.ai_summary,
        estimated_duration=section.estimated_duration,
        is_completed=progress.is_completed,
        progress_percentage=progress.progress_percentage,
        user_notes=progress.notes
    )


@router.put("/courses/{course_id}/sections/{section_id}/complete")
async def mark_section_complete(
    course_id: int,
    section_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Mark a section as completed
    """
    # Verify enrollment
    enrollment = db.query(Enrollment).filter(
        and_(
            Enrollment.user_id == current_user.id,
            Enrollment.course_id == course_id,
            Enrollment.status == EnrollmentStatus.ACTIVE
        )
    ).first()
    
    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled in this course")
    
    # Get progress record
    progress = db.query(ProgressRecord).filter(
        and_(
            ProgressRecord.enrollment_id == enrollment.id,
            ProgressRecord.section_id == section_id
        )
    ).first()
    
    if not progress:
        progress = ProgressRecord(
            enrollment_id=enrollment.id,
            section_id=section_id
        )
        db.add(progress)
    
    # Mark complete
    progress.mark_complete()
    
    # Update enrollment completion percentage
    total_sections = db.query(Section).join(Chapter).filter(
        Chapter.course_id == course_id
    ).count()
    
    completed_sections = db.query(ProgressRecord).filter(
        and_(
            ProgressRecord.enrollment_id == enrollment.id,
            ProgressRecord.is_completed == True
        )
    ).count()
    
    enrollment.update_completion(total_sections, completed_sections)
    
    db.commit()
    
    return {
        "message": "Section marked as complete",
        "course_progress": enrollment.completion_percentage
    }


@router.put("/courses/{course_id}/sections/{section_id}/notes")
async def save_section_notes(
    course_id: int,
    section_id: int,
    notes: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Save personal notes for a section
    
    BRD Requirement: Notes feature in learning module
    """
    # Verify enrollment
    enrollment = db.query(Enrollment).filter(
        and_(
            Enrollment.user_id == current_user.id,
            Enrollment.course_id == course_id
        )
    ).first()
    
    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled in this course")
    
    # Get or create progress record
    progress = db.query(ProgressRecord).filter(
        and_(
            ProgressRecord.enrollment_id == enrollment.id,
            ProgressRecord.section_id == section_id
        )
    ).first()
    
    if not progress:
        progress = ProgressRecord(
            enrollment_id=enrollment.id,
            section_id=section_id
        )
        db.add(progress)
    
    progress.notes = notes
    progress.last_accessed_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Notes saved successfully"}
