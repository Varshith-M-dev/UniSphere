"""
Research API Router

Provides endpoints for:
- Research project management
- Document upload and analysis
- Literature review
- Citation management
- AI-assisted writing

BRD Requirements: 8.3 Research Module
"""

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.research import (
    ResearchProject, ProjectStatus,
    ResearchDocument, DocumentType,
    Citation, CitationStyle,
    ResearchDraft
)
from app.auth.auth_service import current_active_user
from app.services.research_service import (
    ResearchService, DocumentService, 
    LiteratureService, CitationService
)


router = APIRouter(prefix="/research", tags=["Research"])


# ==================== Schemas ====================

class ProjectCreate(BaseModel):
    title: str
    description: Optional[str] = None
    research_type: Optional[str] = None
    field: Optional[str] = None
    keywords: Optional[List[str]] = None


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    abstract: Optional[str] = None
    status: Optional[ProjectStatus] = None
    methodology: Optional[str] = None
    target_completion: Optional[datetime] = None


class DocumentCreate(BaseModel):
    title: str
    document_type: DocumentType = DocumentType.PAPER
    content: Optional[str] = None
    authors: Optional[List[str]] = None
    year: Optional[int] = None
    journal: Optional[str] = None
    doi: Optional[str] = None
    url: Optional[str] = None


class CitationCreate(BaseModel):
    authors: List[str]
    title: str
    year: Optional[int] = None
    source_type: str = "journal"
    journal: Optional[str] = None
    volume: Optional[str] = None
    pages: Optional[str] = None
    doi: Optional[str] = None
    url: Optional[str] = None


class ResearchQuestionAdd(BaseModel):
    question: str


class CompareRequest(BaseModel):
    document_ids: List[int]


class DraftCreate(BaseModel):
    title: str
    outline: Optional[List[dict]] = None


class DraftUpdate(BaseModel):
    abstract: Optional[str] = None
    introduction: Optional[str] = None
    literature_review: Optional[str] = None
    methodology: Optional[str] = None
    results: Optional[str] = None
    discussion: Optional[str] = None
    conclusion: Optional[str] = None


# ==================== Project Endpoints ====================

@router.post("/projects")
async def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Create a new research project
    """
    service = ResearchService(db)
    
    project = service.create_project(
        user_id=current_user.id,
        title=project_data.title,
        description=project_data.description,
        research_type=project_data.research_type,
        field=project_data.field,
        keywords=project_data.keywords
    )
    
    return {
        "id": project.id,
        "title": project.title,
        "status": project.status,
        "created_at": project.created_at
    }


@router.get("/projects")
async def get_projects(
    status: Optional[ProjectStatus] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get all research projects for current user
    """
    service = ResearchService(db)
    projects = service.get_user_projects(current_user.id, status)
    
    return [
        {
            "id": p.id,
            "title": p.title,
            "description": p.description,
            "status": p.status,
            "field": p.field,
            "keywords": p.keywords,
            "document_count": len(p.documents),
            "citation_count": len(p.citations),
            "created_at": p.created_at,
            "updated_at": p.updated_at
        }
        for p in projects
    ]


@router.get("/projects/{project_id}")
async def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get a specific research project with full details
    """
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id,
        ResearchProject.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return {
        "id": project.id,
        "title": project.title,
        "description": project.description,
        "abstract": project.abstract,
        "status": project.status,
        "research_type": project.research_type,
        "field": project.field,
        "keywords": project.keywords,
        "research_questions": project.research_questions,
        "hypotheses": project.hypotheses,
        "methodology": project.methodology,
        "start_date": project.start_date,
        "target_completion": project.target_completion,
        "documents": [
            {"id": d.id, "title": d.title, "type": d.document_type, "is_processed": d.is_processed}
            for d in project.documents
        ],
        "citations": [
            {"id": c.id, "key": c.citation_key, "title": c.title}
            for c in project.citations
        ],
        "drafts": [
            {"id": dr.id, "title": dr.title, "version": dr.version}
            for dr in project.drafts
        ],
        "created_at": project.created_at,
        "updated_at": project.updated_at
    }


@router.put("/projects/{project_id}")
async def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Update a research project
    """
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id,
        ResearchProject.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Update fields
    for field, value in project_data.dict(exclude_unset=True).items():
        setattr(project, field, value)
    
    db.commit()
    db.refresh(project)
    
    return {"message": "Project updated", "project_id": project.id}


@router.post("/projects/{project_id}/research-questions")
async def add_research_question(
    project_id: int,
    data: ResearchQuestionAdd,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Add a research question to the project
    """
    service = ResearchService(db)
    
    try:
        project = service.add_research_question(
            project_id=project_id,
            user_id=current_user.id,
            question=data.question
        )
        return {
            "message": "Research question added",
            "questions": project.research_questions
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ==================== Document Endpoints ====================

@router.post("/projects/{project_id}/documents")
async def add_document(
    project_id: int,
    doc_data: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Add a document to a project
    """
    service = DocumentService(db)
    
    metadata = {
        "authors": doc_data.authors,
        "year": doc_data.year,
        "journal": doc_data.journal,
        "doi": doc_data.doi,
        "url": doc_data.url
    }
    
    try:
        document = service.add_document(
            project_id=project_id,
            user_id=current_user.id,
            title=doc_data.title,
            document_type=doc_data.document_type,
            content=doc_data.content,
            metadata=metadata
        )
        
        return {
            "id": document.id,
            "title": document.title,
            "document_type": document.document_type,
            "is_processed": document.is_processed
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/projects/{project_id}/documents")
async def get_documents(
    project_id: int,
    document_type: Optional[DocumentType] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get all documents for a project
    """
    service = DocumentService(db)
    
    documents = service.get_project_documents(
        project_id=project_id,
        user_id=current_user.id,
        document_type=document_type
    )
    
    return [
        {
            "id": d.id,
            "title": d.title,
            "document_type": d.document_type,
            "authors": d.authors,
            "year": d.publication_year,
            "journal": d.journal,
            "is_processed": d.is_processed,
            "ai_summary": d.ai_summary[:200] + "..." if d.ai_summary and len(d.ai_summary) > 200 else d.ai_summary,
            "key_findings": d.key_findings,
            "themes": d.themes,
            "uploaded_at": d.uploaded_at
        }
        for d in documents
    ]


@router.get("/documents/{document_id}")
async def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get a specific document with full details
    """
    document = db.query(ResearchDocument).join(ResearchProject).filter(
        ResearchDocument.id == document_id,
        ResearchProject.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "id": document.id,
        "title": document.title,
        "document_type": document.document_type,
        "authors": document.authors,
        "year": document.publication_year,
        "journal": document.journal,
        "doi": document.doi,
        "url": document.url,
        "full_text": document.full_text,
        "ai_summary": document.ai_summary,
        "key_findings": document.key_findings,
        "methodology_summary": document.methodology_summary,
        "themes": document.themes,
        "user_notes": document.user_notes,
        "is_processed": document.is_processed,
        "uploaded_at": document.uploaded_at,
        "processed_at": document.processed_at
    }


@router.post("/documents/{document_id}/analyze")
async def analyze_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Analyze a document using AI
    
    Extracts summary, key findings, themes
    """
    service = DocumentService(db)
    
    try:
        document = await service.analyze_document(
            document_id=document_id,
            user_id=current_user.id
        )
        
        return {
            "message": "Document analyzed successfully",
            "document_id": document.id,
            "ai_summary": document.ai_summary,
            "key_findings": document.key_findings,
            "themes": document.themes
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/documents/{document_id}/notes")
async def update_document_notes(
    document_id: int,
    notes: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Update user notes for a document
    """
    document = db.query(ResearchDocument).join(ResearchProject).filter(
        ResearchDocument.id == document_id,
        ResearchProject.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    document.user_notes = notes
    db.commit()
    
    return {"message": "Notes updated"}


# ==================== Literature Review Endpoints ====================

@router.post("/projects/{project_id}/compare")
async def compare_documents(
    project_id: int,
    data: CompareRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Compare multiple documents and generate analysis
    """
    service = LiteratureService(db)
    
    try:
        comparison = await service.compare_documents(
            project_id=project_id,
            user_id=current_user.id,
            document_ids=data.document_ids
        )
        
        return {
            "id": comparison.id,
            "themes": comparison.themes,
            "methodology_comparison": comparison.methodology_comparison,
            "findings_comparison": comparison.findings_comparison,
            "gaps_identified": comparison.gaps_identified,
            "contradictions": comparison.contradictions,
            "summary": comparison.summary,
            "recommendations": comparison.recommendations
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/projects/{project_id}/generate-literature-review")
async def generate_literature_review(
    project_id: int,
    focus_area: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Generate a literature review section based on project documents
    """
    service = LiteratureService(db)
    
    try:
        review = await service.generate_literature_review(
            project_id=project_id,
            user_id=current_user.id,
            focus_area=focus_area
        )
        
        return {
            "literature_review": review,
            "focus_area": focus_area
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ==================== Citation Endpoints ====================

@router.post("/projects/{project_id}/citations")
async def add_citation(
    project_id: int,
    citation_data: CitationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Add a citation to a project
    """
    service = CitationService(db)
    
    try:
        citation = service.add_citation(
            project_id=project_id,
            user_id=current_user.id,
            authors=citation_data.authors,
            title=citation_data.title,
            year=citation_data.year,
            source_type=citation_data.source_type,
            journal=citation_data.journal,
            volume=citation_data.volume,
            pages=citation_data.pages,
            doi=citation_data.doi,
            url=citation_data.url
        )
        
        return {
            "id": citation.id,
            "citation_key": citation.citation_key,
            "formatted_apa": citation.formatted_apa,
            "formatted_mla": citation.formatted_mla,
            "formatted_chicago": citation.formatted_chicago
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/projects/{project_id}/citations")
async def get_citations(
    project_id: int,
    style: CitationStyle = CitationStyle.APA,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get all citations for a project in specified style
    """
    service = CitationService(db)
    
    citations = service.get_project_citations(
        project_id=project_id,
        user_id=current_user.id,
        style=style
    )
    
    return {"style": style, "citations": citations}


@router.get("/projects/{project_id}/bibliography")
async def get_bibliography(
    project_id: int,
    style: CitationStyle = CitationStyle.APA,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Generate full bibliography in specified style
    """
    service = CitationService(db)
    
    bibliography = service.generate_bibliography(
        project_id=project_id,
        user_id=current_user.id,
        style=style
    )
    
    return {"style": style, "bibliography": bibliography}


# ==================== Draft Endpoints ====================

@router.post("/projects/{project_id}/drafts")
async def create_draft(
    project_id: int,
    draft_data: DraftCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Create a new research draft
    """
    # Verify project ownership
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id,
        ResearchProject.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Get latest version
    latest = db.query(ResearchDraft).filter(
        ResearchDraft.project_id == project_id
    ).order_by(ResearchDraft.version.desc()).first()
    
    version = (latest.version + 1) if latest else 1
    
    draft = ResearchDraft(
        project_id=project_id,
        title=draft_data.title,
        version=version,
        outline=draft_data.outline,
        last_edited_by=current_user.id
    )
    
    db.add(draft)
    db.commit()
    db.refresh(draft)
    
    return {
        "id": draft.id,
        "title": draft.title,
        "version": draft.version
    }


@router.get("/drafts/{draft_id}")
async def get_draft(
    draft_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get a specific draft
    """
    draft = db.query(ResearchDraft).join(ResearchProject).filter(
        ResearchDraft.id == draft_id,
        ResearchProject.user_id == current_user.id
    ).first()
    
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    
    return {
        "id": draft.id,
        "title": draft.title,
        "version": draft.version,
        "abstract": draft.abstract,
        "introduction": draft.introduction,
        "literature_review": draft.literature_review,
        "methodology": draft.methodology,
        "results": draft.results,
        "discussion": draft.discussion,
        "conclusion": draft.conclusion,
        "outline": draft.outline,
        "word_count": draft.word_count,
        "ai_suggestions": draft.ai_suggestions,
        "created_at": draft.created_at,
        "updated_at": draft.updated_at
    }


@router.put("/drafts/{draft_id}")
async def update_draft(
    draft_id: int,
    draft_data: DraftUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Update a draft section
    """
    draft = db.query(ResearchDraft).join(ResearchProject).filter(
        ResearchDraft.id == draft_id,
        ResearchProject.user_id == current_user.id
    ).first()
    
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    
    # Update fields
    for field, value in draft_data.dict(exclude_unset=True).items():
        setattr(draft, field, value)
    
    # Update word count
    total_words = 0
    for section in ['abstract', 'introduction', 'literature_review', 'methodology', 
                    'results', 'discussion', 'conclusion']:
        content = getattr(draft, section) or ""
        total_words += len(content.split())
    draft.word_count = total_words
    
    draft.last_edited_by = current_user.id
    
    db.commit()
    db.refresh(draft)
    
    return {"message": "Draft updated", "word_count": draft.word_count}
