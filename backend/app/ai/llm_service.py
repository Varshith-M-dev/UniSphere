"""
LLM Service for AI integration

Supports Anthropic Claude and OpenAI GPT with streaming responses
"""

import anthropic
import openai
from typing import AsyncGenerator, Dict, Optional
import json

from app.config import settings


class LLMService:
    """
    LLM provider abstraction for AI-generated content
    
    Supports:
    - Anthropic Claude (primary)
    - OpenAI GPT-4 (fallback)
    - Streaming responses for real-time UI
    """
    
    def __init__(self, provider: Optional[str] = None):
        """
        Initialize LLM service
        
        Args:
            provider: "anthropic" or "openai", defaults to settings.AI_PROVIDER
        """
        self.provider = provider or settings.AI_PROVIDER
        self.model = settings.AI_MODEL
        self.max_tokens = settings.AI_MAX_TOKENS
        self.temperature = settings.AI_TEMPERATURE
        self._mock_mode = False
        
        # Initialize clients
        if self.provider == "anthropic":
            if not settings.ANTHROPIC_API_KEY:
                print("⚠️ ANTHROPIC_API_KEY not set - running in mock mode")
                self._mock_mode = True
            else:
                self.anthropic_client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        elif self.provider == "openai":
            if not settings.OPENAI_API_KEY:
                print("⚠️ OPENAI_API_KEY not set - running in mock mode")
                self._mock_mode = True
            else:
                openai.api_key = settings.OPENAI_API_KEY
                self.openai_client = openai
        else:
            print(f"⚠️ Unsupported AI provider: {self.provider} - running in mock mode")
            self._mock_mode = True
    
    async def stream_completion(
        self, 
        prompt: str, 
        system: Optional[str] = None,
        context: Optional[str] = None,
        temperature: Optional[float] = None
    ) -> AsyncGenerator[str, None]:
        """
        Stream AI completion with Server-Sent Events
        
        Args:
            prompt: User query or instruction
            system: System prompt (role/behavior)
            context: Retrieved context from vector DB
            temperature: Override default temperature
            
        Yields:
            Text chunks as they're generated
        """
        # Mock mode for development without API keys
        if self._mock_mode:
            async for chunk in self._mock_stream(prompt, context):
                yield chunk
            return
        
        # Build full prompt
        full_prompt = self._build_prompt(prompt, context)
        temp = temperature if temperature is not None else self.temperature
        
        if self.provider == "anthropic":
            async for chunk in self._stream_anthropic(full_prompt, system, temp):
                yield chunk
        elif self.provider == "openai":
            async for chunk in self._stream_openai(full_prompt, system, temp):
                yield chunk
    
    async def _mock_stream(self, prompt: str, context: Optional[str] = None) -> AsyncGenerator[str, None]:
        """Mock streaming response for development"""
        import asyncio
        mock_response = self._get_mock_response(prompt, context)
        words = mock_response.split()
        for word in words:
            yield word + " "
            await asyncio.sleep(0.05)  # Simulate streaming delay
    
    async def _stream_anthropic(
        self, 
        prompt: str, 
        system: Optional[str],
        temperature: float
    ) -> AsyncGenerator[str, None]:
        """Stream from Anthropic Claude"""
        messages = [{"role": "user", "content": prompt}]
        
        with self.anthropic_client.messages.stream(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=temperature,
            system=system or "You are a helpful AI tutor for academic learning.",
            messages=messages,
        ) as stream:
            for text in stream.text_stream:
                yield text
    
    async def _stream_openai(
        self,
        prompt: str,
        system: Optional[str],
        temperature: float
    ) -> AsyncGenerator[str, None]:
        """Stream from OpenAI GPT"""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        response = await self.openai_client.ChatCompletion.acreate(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=self.max_tokens,
            stream=True,
        )
        
        async for chunk in response:
            if chunk.choices[0].delta.get("content"):
                yield chunk.choices[0].delta.content
    
    def _build_prompt(self, prompt: str, context: Optional[str] = None) -> str:
        """
        Build complete prompt with context
        
        Args:
            prompt: User query
            context: Retrieved context from vector DB or course content
            
        Returns:
            Formatted prompt string
        """
        if context:
            return f"""Based on the following context, answer the question.

Context:
{context}

Question: {prompt}

Please provide a clear, accurate answer. If the context doesn't contain enough information, say so and provide general knowledge (clearly marked). Always cite sources when available."""
        else:
            return prompt
    
    async def get_explanation(
        self,
        query: str,
        context: str,
        level: str = "simple"
    ) -> AsyncGenerator[str, None]:
        """
        Get multi-level explanation (BRD requirement)
        
        Args:
            query: Concept to explain
            context: Course context
            level: "simple", "technical", or "examples"
            
        Yields:
            Streamed explanation
        """
        level_prompts = {
            "simple": f"Explain the following concept in simple, layperson terms suitable for beginners:\n\n{query}\n\nContext: {context}",
            "technical": f"Provide a detailed, technical explanation suitable for advanced students:\n\n{query}\n\nContext: {context}",
            "examples": f"Explain the following concept with concrete, practical examples:\n\n{query}\n\nContext: {context}",
        }
        
        system_prompts = {
            "simple": "You are an AI tutor explaining concepts to beginners. Use simple language, avoid jargon, and provide clear explanations.",
            "technical": "You are an AI tutor for advanced students. Provide rigorous, academic explanations with proper terminology.",
            "examples": "You are an AI tutor who teaches through examples. Always provide concrete, real-world examples to illustrate concepts.",
        }
        
        prompt = level_prompts.get(level, level_prompts["simple"])
        system = system_prompts.get(level, system_prompts["simple"])
        
        async for chunk in self.stream_completion(prompt, system=system):
            yield chunk
    
    async def generate_summary(self, content: str, max_length: int = 200) -> str:
        """
        Generate AI summary for course section (BRD requirement)
        
        Args:
            content: Full content text
            max_length: Maximum summary length in words
            
        Returns:
            AI-generated summary
        """
        prompt = f"Summarize the following educational content in {max_length} words or less:\n\n{content}"
        
        full_response = ""
        async for chunk in self.stream_completion(prompt, system="You are a concise summarizer."):
            full_response += chunk
        
        return full_response.strip()
    
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate a complete response (non-streaming)
        
        Args:
            system_prompt: System instructions
            user_prompt: User query
            max_tokens: Optional max tokens override
            
        Returns:
            Complete response string
        """
        full_response = ""
        async for chunk in self.stream_completion(
            user_prompt,
            system=system_prompt
        ):
            full_response += chunk
        
        return full_response.strip()
    
    async def stream_generate(
        self,
        system_prompt: str,
        user_prompt: str
    ) -> AsyncGenerator[str, None]:
        """
        Stream generate response
        
        Args:
            system_prompt: System instructions
            user_prompt: User query
            
        Yields:
            Response chunks
        """
        async for chunk in self.stream_completion(
            user_prompt,
            system=system_prompt
        ):
            yield chunk
    
    def _get_mock_response(self, prompt: str, context: Optional[str] = None) -> str:
        """Generate mock response for development without API keys"""
        if "explain" in prompt.lower() or "what is" in prompt.lower():
            return """This is a mock AI explanation for development purposes. 

The concept you're asking about relates to the course content you're studying. In a production environment with configured API keys, you would receive a detailed, contextual explanation based on the actual course material.

Key points to remember:
1. AI tutoring provides personalized explanations
2. Multi-level explanations (simple, technical, examples) help different learners
3. Citations help verify accuracy

To enable real AI responses, set your ANTHROPIC_API_KEY or OPENAI_API_KEY in the environment."""
        
        elif "summary" in prompt.lower() or "summarize" in prompt.lower():
            return "This is a mock summary. In production, the AI would analyze the content and provide a concise summary highlighting the key points and main concepts."
        
        elif "compare" in prompt.lower():
            return """Mock comparison response:

**Similarities:**
- Both concepts share common foundations
- They are used in similar contexts

**Differences:**
- The first concept focuses on X
- The second concept emphasizes Y

**When to use each:**
- Use the first when you need A
- Use the second when you need B

Note: This is a development mock response."""
        
        else:
            return f"""Mock AI response for: "{prompt[:100]}..."

This is a placeholder response generated in development mode. The AI tutor system is working, but no API keys are configured.

To get real AI responses:
1. Set ANTHROPIC_API_KEY for Claude
2. Or set OPENAI_API_KEY for GPT

The RAG system would normally:
- Search course content for relevant context
- Generate explanations grounded in the material
- Provide citations to source sections
- Detect potential hallucinations"""