"""
RAG (Retrieval Augmented Generation) Service

Combines vector search with LLM to provide context-aware, 
accurate responses grounded in course content.

BRD Requirements:
- AI explanations with course context
- Citation-aware content generation
- Hallucination mitigation through grounding
"""

from typing import List, Dict, Optional, AsyncIterator
from datetime import datetime
import json

from app.ai.vector_store import course_vector_store
from app.ai.llm_service import LLMService
from app.ethics_agent import EthicsAgent
from app.config import settings


class RAGService:
    """
    Retrieval Augmented Generation service for context-aware AI
    
    Features:
    - Semantic search over course content
    - Context-grounded responses
    - Multi-level explanations
    - Citation tracking
    - Hallucination detection
    """
    
    _llm = None
    _ethics = None
    
    def __init__(self):
        self.vector_store = course_vector_store
    
    @property
    def llm(self):
        """Lazy initialization of LLM service"""
        if self._llm is None:
            self._llm = LLMService()
        return self._llm
    
    @property
    def ethics(self):
        """Lazy initialization of Ethics agent"""
        if self._ethics is None:
            self._ethics = EthicsAgent()
        return self._ethics
    
    async def answer_question(
        self,
        question: str,
        course_id: int,
        section_id: Optional[int] = None,
        explanation_level: str = "simple",
        include_citations: bool = True
    ) -> Dict:
        """
        Answer a question using RAG
        
        Args:
            question: User's question
            course_id: Course context
            section_id: Current section (for prioritization)
            explanation_level: simple, technical, or examples
            include_citations: Whether to include source citations
            
        Returns:
            Dict with answer, citations, and metadata
        """
        # 1. Pre-check with ethics agent
        pre_check = self.ethics.pre_check(question)
        if not pre_check["approved"]:
            return {
                "answer": "I cannot answer this question as it may violate academic integrity guidelines.",
                "reason": pre_check.get("reason", "Content policy violation"),
                "citations": [],
                "grounded": False
            }
        
        # 2. Retrieve relevant context
        context_results = self.vector_store.search_course(
            course_id=course_id,
            query=question,
            n_results=5,
            chapter_id=None
        )
        
        # Build context string
        context = self._build_context(context_results)
        
        # 3. Generate response with LLM
        system_prompt = self._get_system_prompt(explanation_level, include_citations)
        
        user_prompt = f"""Based on the following course content, answer the question.

COURSE CONTENT:
{context}

QUESTION: {question}

Remember to:
1. Only use information from the provided course content
2. If the content doesn't cover the topic, say so
3. Cite specific sections when possible
4. Match the explanation level: {explanation_level}
"""
        
        response = await self.llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_tokens=1500
        )
        
        # 4. Post-check with ethics agent
        post_check = self.ethics.post_check(
            response,
            context,
            check_hallucination=True,
            check_citations=include_citations
        )
        
        # 5. Build citations list
        citations = []
        if include_citations and context_results:
            for result in context_results:
                if result["relevance_score"] > 0.5:  # Only high-relevance
                    citations.append({
                        "section_id": result["metadata"].get("section_id"),
                        "section_title": result["metadata"].get("section_title", "Unknown"),
                        "chapter_title": result["metadata"].get("chapter_title", ""),
                        "relevance": round(result["relevance_score"], 2)
                    })
        
        return {
            "answer": response,
            "citations": citations[:3],  # Top 3 citations
            "grounded": len(context_results) > 0,
            "explanation_level": explanation_level,
            "ethics_check": {
                "passed": post_check.get("approved", True),
                "warnings": post_check.get("warnings", [])
            },
            "metadata": {
                "context_chunks_used": len(context_results),
                "model": settings.AI_PROVIDER,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
    
    async def explain_concept(
        self,
        concept: str,
        course_id: int,
        level: str = "simple"
    ) -> Dict:
        """
        Explain a concept at multiple levels
        
        Args:
            concept: Concept to explain
            course_id: Course for context
            level: Explanation level
            
        Returns:
            Explanation with examples and analogies
        """
        # Get relevant context
        context_results = self.vector_store.search_course(
            course_id=course_id,
            query=concept,
            n_results=3
        )
        
        context = self._build_context(context_results)
        
        level_instructions = {
            "simple": "Explain like I'm a complete beginner. Use everyday analogies.",
            "technical": "Provide a detailed technical explanation with proper terminology.",
            "examples": "Explain using concrete examples and real-world applications."
        }
        
        system_prompt = f"""You are an expert tutor. {level_instructions.get(level, level_instructions['simple'])}

Your explanation should:
1. Be grounded in the provided course content
2. Be clear and well-structured
3. Include key points the student should remember
4. Suggest related topics to explore"""

        user_prompt = f"""Using the following course content as reference:

{context}

Explain the concept: "{concept}"
"""
        
        response = await self.llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_tokens=1200
        )
        
        return {
            "concept": concept,
            "explanation": response,
            "level": level,
            "related_sections": [
                {
                    "section_id": r["metadata"].get("section_id"),
                    "title": r["metadata"].get("section_title")
                }
                for r in context_results[:3]
            ]
        }
    
    async def generate_study_guide(
        self,
        course_id: int,
        chapter_id: Optional[int] = None,
        topics: Optional[List[str]] = None
    ) -> Dict:
        """
        Generate a study guide for a course or chapter
        
        Args:
            course_id: Course ID
            chapter_id: Optional specific chapter
            topics: Optional specific topics to focus on
            
        Returns:
            Structured study guide
        """
        # Get course content
        query = " ".join(topics) if topics else "main concepts key topics"
        
        context_results = self.vector_store.search_course(
            course_id=course_id,
            query=query,
            n_results=10,
            chapter_id=chapter_id
        )
        
        context = self._build_context(context_results)
        
        system_prompt = """You are an educational content specialist. Create a comprehensive study guide.

Structure the guide with:
1. Key Concepts - Main ideas to understand
2. Important Terms - Definitions of key vocabulary
3. Review Questions - Questions to test understanding
4. Common Misconceptions - Things students often get wrong
5. Study Tips - Strategies for mastering the material"""

        user_prompt = f"""Based on the following course content, create a study guide:

{context}

Create a structured study guide that will help students prepare for assessments."""
        
        response = await self.llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_tokens=2000
        )
        
        return {
            "study_guide": response,
            "course_id": course_id,
            "chapter_id": chapter_id,
            "covered_sections": [
                r["metadata"].get("section_title")
                for r in context_results
            ],
            "generated_at": datetime.utcnow().isoformat()
        }
    
    async def compare_concepts(
        self,
        concept_a: str,
        concept_b: str,
        course_id: int
    ) -> Dict:
        """
        Compare and contrast two concepts
        
        Args:
            concept_a: First concept
            concept_b: Second concept
            course_id: Course context
            
        Returns:
            Comparison analysis
        """
        # Get context for both concepts
        context_a = self.vector_store.search_course(course_id, concept_a, n_results=3)
        context_b = self.vector_store.search_course(course_id, concept_b, n_results=3)
        
        combined_context = self._build_context(context_a + context_b)
        
        system_prompt = """You are an expert tutor helping students understand relationships between concepts.

Create a clear comparison that includes:
1. Similarities - What the concepts have in common
2. Differences - How they differ
3. Relationship - How they relate to each other
4. When to Use Each - Practical guidance on application"""

        user_prompt = f"""Using this course content:

{combined_context}

Compare and contrast: "{concept_a}" vs "{concept_b}"
"""
        
        response = await self.llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_tokens=1500
        )
        
        return {
            "concept_a": concept_a,
            "concept_b": concept_b,
            "comparison": response,
            "sources": {
                "concept_a_sections": [r["metadata"].get("section_title") for r in context_a],
                "concept_b_sections": [r["metadata"].get("section_title") for r in context_b]
            }
        }
    
    async def stream_answer(
        self,
        question: str,
        course_id: int,
        section_id: Optional[int] = None
    ) -> AsyncIterator[str]:
        """
        Stream an answer for real-time display
        
        Yields chunks of the response as they're generated
        """
        # Get context
        context_results = self.vector_store.search_course(
            course_id=course_id,
            query=question,
            n_results=5
        )
        
        context = self._build_context(context_results)
        
        system_prompt = """You are a helpful AI tutor. Answer based on the provided course content.
Be concise but thorough. Cite sources when possible."""

        user_prompt = f"""Course content:
{context}

Question: {question}"""
        
        async for chunk in self.llm.stream_generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt
        ):
            yield chunk
    
    def _build_context(self, results: List[Dict]) -> str:
        """Build context string from search results"""
        if not results:
            return "No relevant course content found."
        
        parts = []
        for i, result in enumerate(results, 1):
            section_title = result["metadata"].get("section_title", "Unknown Section")
            chapter_title = result["metadata"].get("chapter_title", "")
            
            header = f"[Source {i}: {section_title}"
            if chapter_title:
                header += f" - {chapter_title}"
            header += "]"
            
            parts.append(f"{header}\n{result['content']}")
        
        return "\n\n---\n\n".join(parts)
    
    def _get_system_prompt(self, level: str, include_citations: bool) -> str:
        """Get system prompt based on explanation level"""
        base = """You are an expert AI tutor for UniSphere AI, an academic learning platform.

Your role is to help students understand course material by providing clear, accurate explanations.

Guidelines:
1. ONLY use information from the provided course content
2. If the content doesn't cover something, clearly state that
3. Be encouraging and supportive
4. Break down complex topics into digestible parts"""

        level_addons = {
            "simple": "\n\nExplanation Style: Use simple language, everyday analogies, and avoid jargon.",
            "technical": "\n\nExplanation Style: Use proper technical terminology and detailed explanations.",
            "examples": "\n\nExplanation Style: Focus on concrete examples, code samples, and real-world applications."
        }
        
        prompt = base + level_addons.get(level, level_addons["simple"])
        
        if include_citations:
            prompt += "\n\nCite the source sections when making claims (e.g., 'According to Section X...')."
        
        return prompt


# Singleton instance
rag_service = RAGService()
