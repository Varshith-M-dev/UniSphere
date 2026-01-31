"""
Research Module Models

Supports the research lifecycle with:
- Research projects
- Document management
- Literature tracking
- Citations and references
- Research drafts

BRD Requirements: 8.3 Research Module
"""

from sqlalchemy import (
    Column, Integer, String, ForeignKey, DateTime, 
    Text, Boolean, Enum, Float, JSON
)
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class ProjectStatus(str, enum.Enum):
    """Status of a research project"""
    PLANNING = "planning"       # Initial planning phase
    LITERATURE_REVIEW = "literature_review"  # Gathering sources
    DATA_COLLECTION = "data_collection"      # Collecting data
    ANALYSIS = "analysis"       # Analyzing data
    WRITING = "writing"         # Writing drafts
    REVIEW = "review"           # Under review
    COMPLETED = "completed"     # Finished
    ON_HOLD = "on_hold"         # Paused


class DocumentType(str, enum.Enum):
    """Type of research document"""
    PAPER = "paper"             # Academic paper/article
    THESIS = "thesis"           # Thesis/dissertation
    DATASET = "dataset"         # Data files
    NOTES = "notes"             # Research notes
    DRAFT = "draft"             # Draft document
    REFERENCE = "reference"     # Reference material
    PRESENTATION = "presentation"  # Slides
    OTHER = "other"


class CitationStyle(str, enum.Enum):
    """Citation formatting styles"""
    APA = "apa"
    MLA = "mla"
    CHICAGO = "chicago"
    HARVARD = "harvard"
    IEEE = "ieee"
    VANCOUVER = "vancouver"


class ResearchProject(Base):
    """
    Research project containing documents and citations
    
    BRD: End-to-end research support
    """
    __tablename__ = "research_projects"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Project details
    title = Column(String(300), nullable=False)
    description = Column(Text)
    abstract = Column(Text)
    keywords = Column(JSON)  # ["AI", "machine learning", "education"]
    
    # Status and type
    status = Column(Enum(ProjectStatus), default=ProjectStatus.PLANNING)
    research_type = Column(String(100))  # "qualitative", "quantitative", "mixed"
    field = Column(String(100))  # "Computer Science", "Education", etc.
    
    # Research questions/hypotheses
    research_questions = Column(JSON)  # List of questions
    hypotheses = Column(JSON)  # List of hypotheses
    
    # Methodology
    methodology = Column(Text)
    
    # Timeline
    start_date = Column(DateTime)
    target_completion = Column(DateTime)
    completed_at = Column(DateTime)
    
    # Collaboration
    is_collaborative = Column(Boolean, default=False)
    collaborator_ids = Column(JSON)  # List of user IDs
    
    # AI assistance tracking
    ai_suggestions_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    documents = relationship("ResearchDocument", back_populates="project", cascade="all, delete-orphan")
    citations = relationship("Citation", back_populates="project", cascade="all, delete-orphan")
    drafts = relationship("ResearchDraft", back_populates="project", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ResearchProject(id={self.id}, title='{self.title}', status='{self.status}')>"


class ResearchDocument(Base):
    """
    Document uploaded to a research project
    
    BRD: Document upload and analysis
    """
    __tablename__ = "research_documents"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("research_projects.id"), nullable=False, index=True)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Document info
    title = Column(String(500), nullable=False)
    document_type = Column(Enum(DocumentType), default=DocumentType.PAPER)
    file_name = Column(String(500))
    file_path = Column(String(1000))  # Storage path
    file_size = Column(Integer)  # Bytes
    mime_type = Column(String(100))
    
    # Metadata (extracted or manual)
    authors = Column(JSON)  # ["Author 1", "Author 2"]
    publication_year = Column(Integer)
    journal = Column(String(300))
    doi = Column(String(200))
    url = Column(String(1000))
    
    # AI-extracted content
    full_text = Column(Text)  # Extracted text
    ai_summary = Column(Text)  # AI-generated summary
    key_findings = Column(JSON)  # List of key findings
    methodology_summary = Column(Text)
    
    # Analysis
    relevance_score = Column(Float)  # 0-1 relevance to project
    quality_score = Column(Float)  # AI-assessed quality
    themes = Column(JSON)  # Identified themes
    
    # Notes
    user_notes = Column(Text)
    highlights = Column(JSON)  # Highlighted sections
    
    # Status
    is_processed = Column(Boolean, default=False)
    processing_error = Column(Text)
    
    # Timestamps
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    processed_at = Column(DateTime)
    
    # Relationships
    project = relationship("ResearchProject", back_populates="documents")
    
    def __repr__(self):
        return f"<ResearchDocument(id={self.id}, title='{self.title}', type='{self.document_type}')>"


class Citation(Base):
    """
    Citation/reference for a research project
    
    BRD: Citation support
    """
    __tablename__ = "citations"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("research_projects.id"), nullable=False, index=True)
    document_id = Column(Integer, ForeignKey("research_documents.id"), nullable=True)
    
    # Citation details
    citation_key = Column(String(100))  # e.g., "smith2024"
    
    # Bibliographic info
    authors = Column(JSON, nullable=False)  # ["Smith, J.", "Doe, A."]
    title = Column(String(500), nullable=False)
    year = Column(Integer)
    
    # Source details
    journal = Column(String(300))
    volume = Column(String(50))
    issue = Column(String(50))
    pages = Column(String(50))
    publisher = Column(String(200))
    
    # Identifiers
    doi = Column(String(200))
    isbn = Column(String(50))
    url = Column(String(1000))
    
    # Type
    source_type = Column(String(50))  # "journal", "book", "conference", "website"
    
    # Formatted citations
    formatted_apa = Column(Text)
    formatted_mla = Column(Text)
    formatted_chicago = Column(Text)
    
    # Usage tracking
    times_cited = Column(Integer, default=0)
    
    # Notes
    annotation = Column(Text)  # User's annotation
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    project = relationship("ResearchProject", back_populates="citations")
    
    def __repr__(self):
        return f"<Citation(id={self.id}, key='{self.citation_key}', title='{self.title[:50]}')>"


class ResearchDraft(Base):
    """
    Research draft/manuscript
    
    BRD: Research drafting support
    """
    __tablename__ = "research_drafts"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("research_projects.id"), nullable=False, index=True)
    
    # Draft info
    title = Column(String(500), nullable=False)
    version = Column(Integer, default=1)
    
    # Content sections
    abstract = Column(Text)
    introduction = Column(Text)
    literature_review = Column(Text)
    methodology = Column(Text)
    results = Column(Text)
    discussion = Column(Text)
    conclusion = Column(Text)
    references_section = Column(Text)
    
    # Full content (if not sectioned)
    full_content = Column(Text)
    
    # Outline
    outline = Column(JSON)  # Structured outline
    
    # Word counts
    word_count = Column(Integer, default=0)
    
    # AI assistance
    ai_suggestions = Column(JSON)  # List of AI suggestions
    ai_written_sections = Column(JSON)  # Sections with AI assistance
    
    # Collaboration
    last_edited_by = Column(Integer, ForeignKey("users.id"))
    
    # Status
    is_published = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project = relationship("ResearchProject", back_populates="drafts")
    
    def __repr__(self):
        return f"<ResearchDraft(id={self.id}, title='{self.title}', version={self.version})>"


class LiteratureComparison(Base):
    """
    AI-generated comparison between documents
    
    BRD: Literature review and comparison
    """
    __tablename__ = "literature_comparisons"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("research_projects.id"), nullable=False, index=True)
    
    # Documents being compared
    document_ids = Column(JSON, nullable=False)  # List of document IDs
    
    # Comparison results
    themes = Column(JSON)  # Common themes
    methodology_comparison = Column(Text)
    findings_comparison = Column(Text)
    gaps_identified = Column(JSON)  # Research gaps
    contradictions = Column(JSON)  # Contradictory findings
    
    # Summary
    summary = Column(Text)
    recommendations = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<LiteratureComparison(id={self.id}, documents={len(self.document_ids or [])})>"
