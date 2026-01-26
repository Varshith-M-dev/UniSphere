"""
Research Service

Provides research lifecycle support including:
- Project management
- Document analysis
- Literature review
- Citation management
- AI-assisted writing

BRD Requirements: 8.3 Research Module
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import json
import re

from app.models.research import (
    ResearchProject, ProjectStatus,
    ResearchDocument, DocumentType,
    Citation, CitationStyle,
    ResearchDraft, LiteratureComparison
)
from app.models.user import User
from app.ai.llm_service import LLMService
from app.ai.vector_store import VectorStore
from app.config import settings


class ResearchService:
    """
    Core research project management
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_project(
        self,
        user_id: int,
        title: str,
        description: Optional[str] = None,
        research_type: Optional[str] = None,
        field: Optional[str] = None,
        keywords: Optional[List[str]] = None
    ) -> ResearchProject:
        """Create a new research project"""
        project = ResearchProject(
            user_id=user_id,
            title=title,
            description=description,
            research_type=research_type,
            field=field,
            keywords=keywords,
            status=ProjectStatus.PLANNING,
            start_date=datetime.utcnow()
        )
        
        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)
        
        return project
    
    def get_user_projects(
        self,
        user_id: int,
        status: Optional[ProjectStatus] = None
    ) -> List[ResearchProject]:
        """Get all projects for a user"""
        query = self.db.query(ResearchProject).filter(
            ResearchProject.user_id == user_id
        )
        
        if status:
            query = query.filter(ResearchProject.status == status)
        
        return query.order_by(ResearchProject.updated_at.desc()).all()
    
    def update_project_status(
        self,
        project_id: int,
        user_id: int,
        status: ProjectStatus
    ) -> ResearchProject:
        """Update project status"""
        project = self.db.query(ResearchProject).filter(
            and_(
                ResearchProject.id == project_id,
                ResearchProject.user_id == user_id
            )
        ).first()
        
        if not project:
            raise ValueError("Project not found")
        
        project.status = status
        if status == ProjectStatus.COMPLETED:
            project.completed_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(project)
        
        return project
    
    def add_research_question(
        self,
        project_id: int,
        user_id: int,
        question: str
    ) -> ResearchProject:
        """Add a research question to the project"""
        project = self.db.query(ResearchProject).filter(
            and_(
                ResearchProject.id == project_id,
                ResearchProject.user_id == user_id
            )
        ).first()
        
        if not project:
            raise ValueError("Project not found")
        
        questions = project.research_questions or []
        questions.append(question)
        project.research_questions = questions
        
        self.db.commit()
        self.db.refresh(project)
        
        return project


class DocumentService:
    """
    Document upload, storage, and analysis
    
    BRD: Document upload and analysis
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
    
    def add_document(
        self,
        project_id: int,
        user_id: int,
        title: str,
        document_type: DocumentType,
        content: Optional[str] = None,
        file_path: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> ResearchDocument:
        """Add a document to a project"""
        # Verify project ownership
        project = self.db.query(ResearchProject).filter(
            and_(
                ResearchProject.id == project_id,
                ResearchProject.user_id == user_id
            )
        ).first()
        
        if not project:
            raise ValueError("Project not found")
        
        document = ResearchDocument(
            project_id=project_id,
            uploaded_by=user_id,
            title=title,
            document_type=document_type,
            file_path=file_path,
            full_text=content
        )
        
        # Add metadata if provided
        if metadata:
            document.authors = metadata.get("authors")
            document.publication_year = metadata.get("year")
            document.journal = metadata.get("journal")
            document.doi = metadata.get("doi")
            document.url = metadata.get("url")
        
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        
        return document
    
    async def analyze_document(
        self,
        document_id: int,
        user_id: int
    ) -> ResearchDocument:
        """
        Analyze a document using AI
        
        Extracts:
        - Summary
        - Key findings
        - Methodology
        - Themes
        """
        document = self.db.query(ResearchDocument).join(ResearchProject).filter(
            and_(
                ResearchDocument.id == document_id,
                ResearchProject.user_id == user_id
            )
        ).first()
        
        if not document:
            raise ValueError("Document not found")
        
        if not document.full_text:
            raise ValueError("Document has no content to analyze")
        
        # Generate summary
        summary_prompt = f"""Analyze this research document and provide a concise summary (200-300 words):

Title: {document.title}

Content:
{document.full_text[:8000]}

Provide:
1. Main objective/purpose
2. Key methodology (if applicable)
3. Main findings/arguments
4. Conclusions"""

        summary = await self.llm.generate(
            system_prompt="You are a research analyst. Provide clear, academic summaries.",
            user_prompt=summary_prompt
        )
        document.ai_summary = summary
        
        # Extract key findings
        findings_prompt = f"""Extract the key findings from this research document as a JSON array:

Title: {document.title}
Summary: {summary}

Content excerpt:
{document.full_text[:5000]}

Return a JSON array of 3-5 key findings. Each finding should be a single sentence.
Example: ["Finding 1", "Finding 2", "Finding 3"]"""

        findings_response = await self.llm.generate(
            system_prompt="You are a research analyst. Extract key findings as JSON.",
            user_prompt=findings_prompt
        )
        
        # Parse findings
        try:
            findings_match = re.search(r'\[.*\]', findings_response, re.DOTALL)
            if findings_match:
                document.key_findings = json.loads(findings_match.group())
        except:
            document.key_findings = [findings_response]
        
        # Identify themes
        themes_prompt = f"""Identify the main themes/topics in this document:

Title: {document.title}
Summary: {summary}

Return as a JSON array of theme keywords.
Example: ["machine learning", "education", "assessment"]"""

        themes_response = await self.llm.generate(
            system_prompt="You are a research analyst. Identify themes as JSON.",
            user_prompt=themes_prompt
        )
        
        try:
            themes_match = re.search(r'\[.*\]', themes_response, re.DOTALL)
            if themes_match:
                document.themes = json.loads(themes_match.group())
        except:
            document.themes = []
        
        # Mark as processed
        document.is_processed = True
        document.processed_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(document)
        
        return document
    
    def get_project_documents(
        self,
        project_id: int,
        user_id: int,
        document_type: Optional[DocumentType] = None
    ) -> List[ResearchDocument]:
        """Get all documents for a project"""
        query = self.db.query(ResearchDocument).join(ResearchProject).filter(
            and_(
                ResearchDocument.project_id == project_id,
                ResearchProject.user_id == user_id
            )
        )
        
        if document_type:
            query = query.filter(ResearchDocument.document_type == document_type)
        
        return query.order_by(ResearchDocument.uploaded_at.desc()).all()


class LiteratureService:
    """
    Literature review and comparison
    
    BRD: Literature review and comparison
    """
    
    def __init__(self, db: Session):
        self.db = db
        self._llm = None
    
    @property
    def llm(self):
        if self._llm is None:
            self._llm = LLMService()
        return self._llm
    
    async def compare_documents(
        self,
        project_id: int,
        user_id: int,
        document_ids: List[int]
    ) -> LiteratureComparison:
        """
        Compare multiple documents and identify themes, gaps, contradictions
        """
        # Get documents
        documents = self.db.query(ResearchDocument).join(ResearchProject).filter(
            and_(
                ResearchDocument.id.in_(document_ids),
                ResearchProject.user_id == user_id,
                ResearchProject.id == project_id
            )
        ).all()
        
        if len(documents) < 2:
            raise ValueError("Need at least 2 documents to compare")
        
        # Build comparison prompt
        docs_summary = "\n\n".join([
            f"Document {i+1}: {d.title}\nSummary: {d.ai_summary or 'No summary'}\nFindings: {d.key_findings or []}"
            for i, d in enumerate(documents)
        ])
        
        comparison_prompt = f"""Compare these research documents:

{docs_summary}

Provide a comprehensive comparison including:
1. COMMON THEMES: What themes appear across multiple documents?
2. METHODOLOGY COMPARISON: How do the methodologies differ?
3. FINDINGS COMPARISON: How do the findings relate to each other?
4. RESEARCH GAPS: What gaps in the literature are revealed?
5. CONTRADICTIONS: Are there any contradictory findings?
6. SYNTHESIS: How can these works be synthesized?

Provide detailed analysis for each section."""

        comparison_response = await self.llm.generate(
            system_prompt="You are a literature review expert. Provide thorough comparative analysis.",
            user_prompt=comparison_prompt
        )
        
        # Parse sections from response
        sections = self._parse_comparison_sections(comparison_response)
        
        # Create comparison record
        comparison = LiteratureComparison(
            project_id=project_id,
            document_ids=document_ids,
            themes=sections.get("themes", []),
            methodology_comparison=sections.get("methodology", ""),
            findings_comparison=sections.get("findings", ""),
            gaps_identified=sections.get("gaps", []),
            contradictions=sections.get("contradictions", []),
            summary=comparison_response,
            recommendations=sections.get("synthesis", "")
        )
        
        self.db.add(comparison)
        self.db.commit()
        self.db.refresh(comparison)
        
        return comparison
    
    def _parse_comparison_sections(self, response: str) -> Dict:
        """Parse comparison response into sections"""
        sections = {
            "themes": [],
            "methodology": "",
            "findings": "",
            "gaps": [],
            "contradictions": [],
            "synthesis": ""
        }
        
        # Simple parsing - in production, use more robust parsing
        current_section = None
        current_content = []
        
        for line in response.split("\n"):
            line_lower = line.lower()
            if "common themes" in line_lower or "themes:" in line_lower:
                current_section = "themes"
                current_content = []
            elif "methodology" in line_lower:
                if current_section:
                    sections[current_section] = "\n".join(current_content)
                current_section = "methodology"
                current_content = []
            elif "findings" in line_lower:
                if current_section:
                    sections[current_section] = "\n".join(current_content)
                current_section = "findings"
                current_content = []
            elif "gaps" in line_lower:
                if current_section:
                    sections[current_section] = "\n".join(current_content)
                current_section = "gaps"
                current_content = []
            elif "contradiction" in line_lower:
                if current_section:
                    sections[current_section] = "\n".join(current_content)
                current_section = "contradictions"
                current_content = []
            elif "synthesis" in line_lower or "synthesize" in line_lower:
                if current_section:
                    sections[current_section] = "\n".join(current_content)
                current_section = "synthesis"
                current_content = []
            else:
                current_content.append(line)
        
        if current_section:
            sections[current_section] = "\n".join(current_content)
        
        return sections
    
    async def generate_literature_review(
        self,
        project_id: int,
        user_id: int,
        focus_area: Optional[str] = None
    ) -> str:
        """
        Generate a literature review section based on project documents
        """
        # Get all analyzed documents
        documents = self.db.query(ResearchDocument).join(ResearchProject).filter(
            and_(
                ResearchDocument.project_id == project_id,
                ResearchProject.user_id == user_id,
                ResearchDocument.is_processed == True
            )
        ).all()
        
        if not documents:
            raise ValueError("No analyzed documents found")
        
        # Build document summaries
        doc_summaries = "\n\n".join([
            f"Source: {d.title} ({d.publication_year or 'n.d.'})\n"
            f"Authors: {', '.join(d.authors or ['Unknown'])}\n"
            f"Summary: {d.ai_summary or 'No summary'}\n"
            f"Key Findings: {d.key_findings or []}"
            for d in documents
        ])
        
        prompt = f"""Generate a literature review section based on these sources:

{doc_summaries}

{"Focus on: " + focus_area if focus_area else ""}

Write a cohesive literature review that:
1. Introduces the topic and its importance
2. Organizes sources thematically
3. Identifies consensus and debates
4. Highlights research gaps
5. Concludes with how this informs the current research

Use academic writing style. Reference sources by author and year (e.g., Smith, 2024).
Length: 500-800 words."""

        review = await self.llm.generate(
            system_prompt="You are an academic writer specializing in literature reviews.",
            user_prompt=prompt
        )
        
        return review


class CitationService:
    """
    Citation management and formatting
    
    BRD: Citation support
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def add_citation(
        self,
        project_id: int,
        user_id: int,
        authors: List[str],
        title: str,
        year: Optional[int] = None,
        source_type: str = "journal",
        journal: Optional[str] = None,
        volume: Optional[str] = None,
        pages: Optional[str] = None,
        doi: Optional[str] = None,
        url: Optional[str] = None
    ) -> Citation:
        """Add a citation to a project"""
        # Verify project ownership
        project = self.db.query(ResearchProject).filter(
            and_(
                ResearchProject.id == project_id,
                ResearchProject.user_id == user_id
            )
        ).first()
        
        if not project:
            raise ValueError("Project not found")
        
        # Generate citation key
        first_author = authors[0].split(",")[0].split()[-1] if authors else "unknown"
        citation_key = f"{first_author.lower()}{year or 'nd'}"
        
        # Check for duplicates and add suffix if needed
        existing = self.db.query(Citation).filter(
            and_(
                Citation.project_id == project_id,
                Citation.citation_key.like(f"{citation_key}%")
            )
        ).count()
        
        if existing > 0:
            citation_key = f"{citation_key}{chr(97 + existing)}"  # Add a, b, c...
        
        citation = Citation(
            project_id=project_id,
            citation_key=citation_key,
            authors=authors,
            title=title,
            year=year,
            source_type=source_type,
            journal=journal,
            volume=volume,
            pages=pages,
            doi=doi,
            url=url
        )
        
        # Generate formatted citations
        citation.formatted_apa = self._format_apa(citation)
        citation.formatted_mla = self._format_mla(citation)
        citation.formatted_chicago = self._format_chicago(citation)
        
        self.db.add(citation)
        self.db.commit()
        self.db.refresh(citation)
        
        return citation
    
    def _format_apa(self, citation: Citation) -> str:
        """Format citation in APA style"""
        authors = citation.authors or []
        
        if len(authors) == 1:
            author_str = authors[0]
        elif len(authors) == 2:
            author_str = f"{authors[0]} & {authors[1]}"
        elif len(authors) > 2:
            author_str = f"{authors[0]} et al."
        else:
            author_str = "Unknown"
        
        year = f"({citation.year})" if citation.year else "(n.d.)"
        title = citation.title
        
        if citation.source_type == "journal":
            journal = f"*{citation.journal}*" if citation.journal else ""
            vol_pages = ""
            if citation.volume:
                vol_pages = f", *{citation.volume}*"
                if citation.pages:
                    vol_pages += f", {citation.pages}"
            return f"{author_str} {year}. {title}. {journal}{vol_pages}."
        
        return f"{author_str} {year}. *{title}*."
    
    def _format_mla(self, citation: Citation) -> str:
        """Format citation in MLA style"""
        authors = citation.authors or []
        
        if len(authors) >= 1:
            author_str = authors[0]
            if len(authors) > 1:
                author_str += ", et al."
        else:
            author_str = "Unknown"
        
        title = f'"{citation.title}"'
        year = str(citation.year) if citation.year else "n.d."
        
        if citation.source_type == "journal":
            journal = f"*{citation.journal}*" if citation.journal else ""
            return f'{author_str}. {title} {journal}, {year}.'
        
        return f'{author_str}. *{citation.title}*. {year}.'
    
    def _format_chicago(self, citation: Citation) -> str:
        """Format citation in Chicago style"""
        authors = citation.authors or []
        
        if len(authors) >= 1:
            author_str = authors[0]
            if len(authors) == 2:
                author_str += f" and {authors[1]}"
            elif len(authors) > 2:
                author_str += " et al."
        else:
            author_str = "Unknown"
        
        title = f'"{citation.title}"'
        year = str(citation.year) if citation.year else "n.d."
        
        if citation.source_type == "journal":
            journal = f"*{citation.journal}*" if citation.journal else ""
            return f'{author_str}. {title} {journal} ({year}).'
        
        return f'{author_str}. *{citation.title}*. {year}.'
    
    def get_project_citations(
        self,
        project_id: int,
        user_id: int,
        style: CitationStyle = CitationStyle.APA
    ) -> List[Dict]:
        """Get all citations for a project in specified style"""
        citations = self.db.query(Citation).join(ResearchProject).filter(
            and_(
                Citation.project_id == project_id,
                ResearchProject.user_id == user_id
            )
        ).order_by(Citation.citation_key).all()
        
        result = []
        for c in citations:
            formatted = c.formatted_apa
            if style == CitationStyle.MLA:
                formatted = c.formatted_mla
            elif style == CitationStyle.CHICAGO:
                formatted = c.formatted_chicago
            
            result.append({
                "id": c.id,
                "citation_key": c.citation_key,
                "formatted": formatted,
                "title": c.title,
                "authors": c.authors,
                "year": c.year
            })
        
        return result
    
    def generate_bibliography(
        self,
        project_id: int,
        user_id: int,
        style: CitationStyle = CitationStyle.APA
    ) -> str:
        """Generate full bibliography in specified style"""
        citations = self.get_project_citations(project_id, user_id, style)
        
        bibliography = f"References ({style.value.upper()})\n\n"
        for c in citations:
            bibliography += f"{c['formatted']}\n\n"
        
        return bibliography
