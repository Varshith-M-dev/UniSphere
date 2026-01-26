
"""
Enhanced Ethics Agent for AI Academic Integrity

Provides pre-check and post-check validation for AI-generated content
with transparency markers, hallucination detection, and citation verification.
"""

import re
from typing import Dict, List, Optional
from datetime import datetime


class EthicsAgent:
    """
    Ethical AI safeguards for academic integrity
    
    Features:
    - Pre-check: Input validation, abuse detection
    - Post-check: Hallucination detection, citation verification
    - Transparency: AI-generated content markers
    - Confidence scoring: Reliability indicators
    """
    
    def __init__(self):
        self.citation_pattern = r'\[(\d+)\]|\(.*?\d{4}.*?\)|doi:\s*\S+|arxiv:\s*\S+'
        self.hedging_words = {'might', 'possibly', 'perhaps', 'maybe', 'could', 
                             'may', 'uncertain', 'unclear', 'potentially'}
        self.confidence_claims = {'definitely', 'certainly', 'always', 'never', 
                                 'absolutely', 'clearly', 'obviously'}
        
    def pre_check(self, prompt: str, user_id: Optional[int] = None) -> Dict:
        """
        Validate user input before AI processing
        
        Args:
            prompt: User's query or input
            user_id: Optional user ID for rate limiting
            
        Returns:
            Dict with 'safe' boolean and optional 'warnings' list
        """
        warnings = []
        
        # Check for empty or extremely short prompts
        if len(prompt.strip()) < 3:
            return {"safe": False, "warnings": ["Prompt too short"]}
        
        # Check for potential academic misconduct patterns
        misconduct_patterns = [
            r'write\s+(my|this)\s+(essay|paper|assignment|homework)',
            r'solve\s+(this|these)\s+(problem|question|exam)',
            r'give\s+me\s+the\s+answer\s+to',
        ]
        
        for pattern in misconduct_patterns:
            if re.search(pattern, prompt.lower()):
                warnings.append("Detected potential academic misconduct request")
                # Don't block, but warn - user intent may be legitimate
        
        # Check for extremely long prompts (potential abuse)
        if len(prompt) > 10000:
            warnings.append("Prompt exceeds recommended length")
        
        # TODO: Implement rate limiting per user
        # TODO: Check for sensitive/inappropriate content
        
        return {
            "safe": True,
            "warnings": warnings,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def post_check(self, response: str, context: str = "", query: str = "") -> Dict:
        """
        Validate AI-generated output
        
        Args:
            response: AI-generated text
            context: Course/document context used in generation
            query: Original user query
            
        Returns:
            Dict with confidence score, citations, hallucination risk, and transparency info
        """
        confidence = self._calculate_confidence(response, context)
        citations = self._extract_citations(response)
        hallucination_risk = self._detect_hallucination(response, context, citations)
        
        return {
            "confidence": confidence,
            "citations": citations,
            "citation_count": len(citations),
            "hallucination_risk": hallucination_risk,
            "transparency_marker": "🤖 AI-generated",
            "model": "anthropic/claude-3-sonnet",  # Will be dynamic
            "generated_at": datetime.utcnow().isoformat(),
            "requires_review": hallucination_risk == "high" or confidence < 0.6
        }
    
    def _calculate_confidence(self, response: str, context: str) -> float:
        """
        Calculate confidence score (0.0 to 1.0) for AI response
        
        Heuristics:
        - Has citations: +confidence
        - Uses hedging language: -confidence  
        - Makes absolute claims without evidence: -confidence
        - Aligns with provided context: +confidence
        - Longer, detailed responses: +confidence (moderate boost)
        """
        score = 0.7  # Base confidence
        
        # Citation bonus
        citations = self._extract_citations(response)
        if len(citations) > 0:
            score += min(0.15, len(citations) * 0.03)  # Max +0.15
        
        # Hedging language (shows AI awareness of uncertainty)
        words = response.lower().split()
        hedging_count = sum(1 for word in words if word in self.hedging_words)
        if hedging_count > len(words) * 0.05:  # More than 5% hedging
            score -= 0.1
        
        # Absolute claims without citations (red flag)
        absolute_count = sum(1 for word in words if word in self.confidence_claims)
        if absolute_count > 0 and len(citations) == 0:
            score -= 0.15
        
        # Response length (very short responses may be incomplete)
        if len(response) < 100:
            score -= 0.05
        elif len(response) > 300:
            score += 0.05
        
        # Context alignment (basic check)
        if context and len(context) > 50:
            # Check if response reuses context terminology
            context_words = set(re.findall(r'\b\w{5,}\b', context.lower()))
            response_words = set(re.findall(r'\b\w{5,}\b', response.lower()))
            overlap = len(context_words & response_words)
            if overlap > 3:
                score += 0.05
        
        # Clamp to [0, 1]
        return max(0.0, min(1.0, score))
    
    def _extract_citations(self, text: str) -> List[str]:
        """
        Extract citation markers from text
        
        Patterns matched:
        - [1], [2], etc.
        - (Author, 2023)
        - doi:10.xxxx/xxxx
        - arxiv:2301.xxxxx
        """
        citations = re.findall(self.citation_pattern, text)
        return list(set(citations))  # Deduplicate
    
    def _detect_hallucination(self, response: str, context: str, citations: List[str]) -> str:
        """
        Detect potential hallucinations in AI response
        
        Returns:
            "low", "medium", or "high" risk assessment
        """
        risk_score = 0
        
        # No citations for factual claims is a risk
        if len(citations) == 0 and len(response) > 200:
            # Check if making factual claims (numbers, dates, names)
            if re.search(r'\d{4}|\d+%|\d+\.\d+', response):
                risk_score += 1
        
        # Contradictions with context (very basic check)
        if context:
            # TODO: Use more sophisticated semantic similarity
            # For now, check for direct contradictions
            if "not" in response.lower() and any(
                word in response.lower() for word in context.lower().split()
            ):
                risk_score += 1
        
        # Extremely specific claims without sources
        specific_patterns = [
            r'\d+\.\d+%',  # e.g., "23.4%"
            r'study\s+found',
            r'research\s+shows',
            r'according\s+to',
        ]
        specific_count = sum(1 for p in specific_patterns if re.search(p, response.lower()))
        if specific_count > 0 and len(citations) == 0:
            risk_score += 1
        
        # Confidence claims without evidence
        if any(word in response.lower() for word in self.confidence_claims):
            if len(citations) == 0:
                risk_score += 1
        
        # Map risk score to category
        if risk_score >= 3:
            return "high"
        elif risk_score >= 1:
            return "medium"
        else:
            return "low"
    
    def add_transparency_markers(self, content: str, metadata: Dict) -> Dict:
        """
        Add transparency markers to AI-generated content
        
        Args:
            content: AI-generated text
            metadata: Post-check metadata
            
        Returns:
            Formatted response with transparency info
        """
        return {
            "content": content,
            "metadata": {
                **metadata,
                "disclaimer": "This response was generated by AI and should be verified for academic use.",
                "review_required": metadata.get("requires_review", False)
            }
        }
    
    def verify_citation(self, citation: str) -> Dict:
        """
        Verify if a citation is properly formatted and potentially valid
        
        TODO: Integrate with academic databases (Google Scholar, CrossRef)
        
        Args:
            citation: Citation string to verify
            
        Returns:
            Dict with 'valid' boolean and 'format' type
        """
        # Basic format detection
        if re.match(r'^\[\d+\]$', citation):
            return {"valid": True, "format": "numeric"}
        elif re.match(r'^\(.*?\d{4}.*?\)$', citation):
            return {"valid": True, "format": "author-year"}
        elif citation.startswith('doi:'):
            return {"valid": True, "format": "doi"}
        elif citation.startswith('arxiv:'):
            return {"valid": True, "format": "arxiv"}
        else:
            return {"valid": False, "format": "unknown"}
