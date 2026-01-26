"""
AI Quiz Generator

Uses LLM service to generate quizzes from course content

BRD Requirement: 8.1 Adaptive quizzes and assessments
"""

import json
import re
from typing import List, Optional
from pydantic import BaseModel

from app.config import settings
from app.ai.llm_service import LLMService
from app.ethics_agent import EthicsAgent
from app.models.assessment import QuestionType, DifficultyLevel


class GeneratedQuestion(BaseModel):
    """Schema for AI-generated question"""
    question_text: str
    question_type: str
    difficulty: str
    options: Optional[List[dict]] = None
    correct_answer: str | List[str]
    explanation: str


class QuizGenerationResult(BaseModel):
    """Result of quiz generation"""
    success: bool
    questions: List[GeneratedQuestion] = []
    error: Optional[str] = None
    metadata: dict = {}


class AIQuizGenerator:
    """
    AI-powered quiz generator using LLM
    
    Features:
    - Generate multiple choice questions from content
    - Support different difficulty levels
    - Include explanations for answers
    - Ethical validation of generated content
    """
    
    def __init__(self):
        self.ethics_agent = EthicsAgent()
        
    async def generate_quiz(
        self,
        content: str,
        num_questions: int = 5,
        difficulty: DifficultyLevel = DifficultyLevel.MEDIUM,
        question_types: List[QuestionType] = None,
        topic: str = None
    ) -> QuizGenerationResult:
        """
        Generate quiz questions from content
        
        Args:
            content: Source content to generate questions from
            num_questions: Number of questions to generate
            difficulty: Difficulty level for questions
            question_types: Types of questions to generate (default: multiple choice)
            topic: Optional topic focus for questions
            
        Returns:
            QuizGenerationResult with generated questions
        """
        if not settings.ENABLE_AI_QUIZ_GENERATION:
            return QuizGenerationResult(
                success=False,
                error="AI quiz generation is disabled"
            )
        
        # Default to multiple choice if not specified
        if question_types is None:
            question_types = [QuestionType.MULTIPLE_CHOICE]
        
        # Pre-check content
        pre_check = self.ethics_agent.pre_check(content)
        if not pre_check["safe"]:
            return QuizGenerationResult(
                success=False,
                error=f"Content flagged: {', '.join(pre_check['warnings'])}"
            )
        
        # Build prompt
        prompt = self._build_generation_prompt(
            content=content,
            num_questions=num_questions,
            difficulty=difficulty.value,
            question_types=[qt.value for qt in question_types],
            topic=topic
        )
        
        try:
            # Initialize LLM service
            llm_service = LLMService()
            
            # Generate quiz questions
            full_response = ""
            async for chunk in llm_service.stream_completion(
                prompt=prompt,
                system=self._get_system_prompt(),
                temperature=0.7
            ):
                full_response += chunk
            
            # Parse response
            questions = self._parse_generated_questions(full_response)
            
            # Post-check generated content
            for question in questions:
                post_check = self.ethics_agent.post_check(
                    question.question_text + " " + question.explanation,
                    content
                )
                if post_check["hallucination_risk"] == "high":
                    question.explanation += "\n\n⚠️ Note: This explanation may require verification."
            
            return QuizGenerationResult(
                success=True,
                questions=questions,
                metadata={
                    "source_length": len(content),
                    "difficulty": difficulty.value,
                    "question_types": [qt.value for qt in question_types],
                    "generated_count": len(questions)
                }
            )
            
        except ValueError as e:
            # LLM service not configured
            return QuizGenerationResult(
                success=False,
                error=str(e)
            )
        except Exception as e:
            return QuizGenerationResult(
                success=False,
                error=f"Generation failed: {str(e)}"
            )
    
    def _get_system_prompt(self) -> str:
        """System prompt for quiz generation"""
        return """You are an expert educational assessment designer. Your role is to create high-quality quiz questions that:

1. Test understanding, not just memorization
2. Are clear, unambiguous, and well-structured
3. Have plausible distractors (wrong answers) that reflect common misconceptions
4. Include helpful explanations that teach, not just reveal the answer
5. Are appropriate for the specified difficulty level

Always respond with valid JSON following the exact schema provided. Do not include any text outside the JSON."""

    def _build_generation_prompt(
        self,
        content: str,
        num_questions: int,
        difficulty: str,
        question_types: List[str],
        topic: Optional[str]
    ) -> str:
        """Build the prompt for quiz generation"""
        
        topic_instruction = f"Focus specifically on the topic: {topic}" if topic else "Cover the main concepts from the content"
        
        difficulty_guidelines = {
            "easy": "Questions should test basic recall and understanding. Use straightforward language.",
            "medium": "Questions should test application and analysis. Include some questions that require connecting concepts.",
            "hard": "Questions should test synthesis and evaluation. Include questions that require deep understanding and critical thinking."
        }
        
        return f"""Generate {num_questions} quiz questions based on the following educational content.

CONTENT:
---
{content[:4000]}  # Limit content length
---

REQUIREMENTS:
- Difficulty Level: {difficulty.upper()}
  {difficulty_guidelines.get(difficulty, difficulty_guidelines['medium'])}
- Question Types: {', '.join(question_types)}
- {topic_instruction}

For multiple choice questions:
- Provide exactly 4 options (a, b, c, d)
- Make all options plausible
- Only one correct answer

OUTPUT FORMAT (respond with valid JSON only):
{{
  "questions": [
    {{
      "question_text": "The question text here?",
      "question_type": "multiple_choice",
      "difficulty": "{difficulty}",
      "options": [
        {{"id": "a", "text": "Option A"}},
        {{"id": "b", "text": "Option B"}},
        {{"id": "c", "text": "Option C"}},
        {{"id": "d", "text": "Option D"}}
      ],
      "correct_answer": "a",
      "explanation": "Explanation of why A is correct and why other options are incorrect."
    }}
  ]
}}

Generate {num_questions} questions now:"""

    def _parse_generated_questions(self, response: str) -> List[GeneratedQuestion]:
        """Parse LLM response into GeneratedQuestion objects"""
        questions = []
        
        # Try to extract JSON from response
        try:
            # Find JSON in response (may be wrapped in markdown code blocks)
            json_match = re.search(r'\{[\s\S]*\}', response)
            if not json_match:
                return questions
            
            data = json.loads(json_match.group())
            
            for q in data.get("questions", []):
                questions.append(GeneratedQuestion(
                    question_text=q.get("question_text", ""),
                    question_type=q.get("question_type", "multiple_choice"),
                    difficulty=q.get("difficulty", "medium"),
                    options=q.get("options"),
                    correct_answer=q.get("correct_answer", ""),
                    explanation=q.get("explanation", "")
                ))
                
        except json.JSONDecodeError:
            # Try line-by-line parsing as fallback
            pass
        
        return questions
    
    async def generate_adaptive_question(
        self,
        content: str,
        previous_questions: List[dict],
        performance: float,  # 0-1, user's performance so far
        topic: str = None
    ) -> Optional[GeneratedQuestion]:
        """
        Generate a single adaptive question based on performance
        
        BRD Requirement: Adaptive quizzes
        
        Args:
            content: Source content
            previous_questions: Questions already asked (to avoid repetition)
            performance: User's performance score (0-1)
            topic: Optional topic focus
            
        Returns:
            Single generated question adjusted for performance
        """
        # Determine difficulty based on performance
        if performance < 0.4:
            difficulty = DifficultyLevel.EASY
        elif performance < 0.7:
            difficulty = DifficultyLevel.MEDIUM
        else:
            difficulty = DifficultyLevel.HARD
        
        # Build context about previous questions
        previous_context = "\n".join([
            f"- Already asked: {q.get('question_text', '')[:100]}..."
            for q in previous_questions[-5:]  # Last 5 questions
        ])
        
        prompt = f"""Generate ONE quiz question based on the content below.
        
The student's current performance is {performance*100:.0f}%, so generate a {difficulty.value.upper()} difficulty question.

CONTENT:
{content[:3000]}

PREVIOUS QUESTIONS (avoid similar questions):
{previous_context}

{f"Focus on topic: {topic}" if topic else ""}

Generate a single question that is different from the previous ones.
Respond with valid JSON:
{{
  "question_text": "...",
  "question_type": "multiple_choice",
  "difficulty": "{difficulty.value}",
  "options": [...],
  "correct_answer": "...",
  "explanation": "..."
}}"""

        try:
            llm_service = LLMService()
            
            full_response = ""
            async for chunk in llm_service.stream_completion(
                prompt=prompt,
                system=self._get_system_prompt(),
                temperature=0.8  # Slightly higher for variety
            ):
                full_response += chunk
            
            questions = self._parse_generated_questions(f'{{"questions": [{full_response}]}}')
            return questions[0] if questions else None
            
        except Exception:
            return None
