"""
Vector Store Service using ChromaDB

Provides semantic search and RAG (Retrieval Augmented Generation) capabilities
for course content, enabling context-aware AI responses.

BRD Requirement: AI-powered explanations with course context
"""

import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from typing import List, Dict, Optional, Any
import hashlib
import json
from pathlib import Path

from app.config import settings


class VectorStore:
    """
    Vector store for semantic search over course content
    
    Features:
    - Document embedding and storage
    - Semantic similarity search
    - Context retrieval for RAG
    - Collection management per course
    """
    
    _instance = None
    _client = None
    
    def __new__(cls):
        """Singleton pattern for vector store"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._initialize_client()
        return cls._instance
    
    @classmethod
    def _initialize_client(cls):
        """Initialize ChromaDB client"""
        # Use persistent storage in production, ephemeral for dev
        persist_directory = Path(settings.CHROMA_PERSIST_DIR)
        persist_directory.mkdir(parents=True, exist_ok=True)
        
        cls._client = chromadb.PersistentClient(
            path=str(persist_directory),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Use default embedding function (all-MiniLM-L6-v2)
        # In production, could use OpenAI or custom embeddings
        cls._embedding_fn = embedding_functions.DefaultEmbeddingFunction()
    
    @property
    def client(self) -> chromadb.ClientAPI:
        """Get ChromaDB client"""
        return self._client
    
    def get_or_create_collection(self, name: str) -> chromadb.Collection:
        """
        Get or create a collection
        
        Args:
            name: Collection name (e.g., "course_1_sections")
            
        Returns:
            ChromaDB collection
        """
        # Sanitize collection name
        safe_name = name.replace(" ", "_").replace("-", "_").lower()
        
        return self.client.get_or_create_collection(
            name=safe_name,
            embedding_function=self._embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_documents(
        self,
        collection_name: str,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: Optional[List[str]] = None
    ) -> None:
        """
        Add documents to a collection
        
        Args:
            collection_name: Target collection
            documents: List of text content
            metadatas: List of metadata dicts (section_id, chapter_id, etc.)
            ids: Optional document IDs (auto-generated if not provided)
        """
        collection = self.get_or_create_collection(collection_name)
        
        # Generate IDs if not provided
        if ids is None:
            ids = [
                hashlib.md5(doc.encode()).hexdigest()[:16]
                for doc in documents
            ]
        
        # Add in batches to avoid memory issues
        batch_size = 100
        for i in range(0, len(documents), batch_size):
            batch_docs = documents[i:i+batch_size]
            batch_metas = metadatas[i:i+batch_size]
            batch_ids = ids[i:i+batch_size]
            
            collection.upsert(
                documents=batch_docs,
                metadatas=batch_metas,
                ids=batch_ids
            )
    
    def search(
        self,
        collection_name: str,
        query: str,
        n_results: int = 5,
        where: Optional[Dict] = None,
        where_document: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Semantic search in a collection
        
        Args:
            collection_name: Collection to search
            query: Search query text
            n_results: Number of results to return
            where: Metadata filter (e.g., {"chapter_id": 1})
            where_document: Document content filter
            
        Returns:
            Dict with documents, metadatas, distances, ids
        """
        collection = self.get_or_create_collection(collection_name)
        
        results = collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where,
            where_document=where_document
        )
        
        return {
            "documents": results["documents"][0] if results["documents"] else [],
            "metadatas": results["metadatas"][0] if results["metadatas"] else [],
            "distances": results["distances"][0] if results["distances"] else [],
            "ids": results["ids"][0] if results["ids"] else []
        }
    
    def delete_collection(self, collection_name: str) -> None:
        """Delete a collection"""
        try:
            safe_name = collection_name.replace(" ", "_").replace("-", "_").lower()
            self.client.delete_collection(safe_name)
        except Exception:
            pass  # Collection doesn't exist
    
    def get_collection_stats(self, collection_name: str) -> Dict[str, Any]:
        """Get collection statistics"""
        try:
            collection = self.get_or_create_collection(collection_name)
            return {
                "name": collection_name,
                "count": collection.count(),
                "metadata": collection.metadata
            }
        except Exception as e:
            return {"error": str(e)}


class CourseVectorStore:
    """
    Higher-level interface for course content vectorization
    """
    
    def __init__(self):
        self.store = VectorStore()
    
    def _get_collection_name(self, course_id: int) -> str:
        """Generate collection name for a course"""
        return f"course_{course_id}_content"
    
    def index_section(
        self,
        course_id: int,
        section_id: int,
        chapter_id: int,
        title: str,
        content: str,
        chapter_title: str = ""
    ) -> None:
        """
        Index a section's content for semantic search
        
        Splits content into chunks for better retrieval
        """
        collection_name = self._get_collection_name(course_id)
        
        # Split content into chunks (paragraphs or fixed size)
        chunks = self._split_into_chunks(content, max_chars=1000)
        
        documents = []
        metadatas = []
        ids = []
        
        for i, chunk in enumerate(chunks):
            # Prepend title for context
            doc = f"Section: {title}\n\n{chunk}"
            
            documents.append(doc)
            metadatas.append({
                "course_id": course_id,
                "chapter_id": chapter_id,
                "section_id": section_id,
                "section_title": title,
                "chapter_title": chapter_title,
                "chunk_index": i
            })
            ids.append(f"section_{section_id}_chunk_{i}")
        
        self.store.add_documents(
            collection_name=collection_name,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
    
    def index_course(self, course_id: int, sections: List[Dict]) -> int:
        """
        Index all sections of a course
        
        Args:
            course_id: Course ID
            sections: List of section dicts with id, title, content, chapter_id
            
        Returns:
            Number of sections indexed
        """
        count = 0
        for section in sections:
            if section.get("content_text"):
                self.index_section(
                    course_id=course_id,
                    section_id=section["id"],
                    chapter_id=section.get("chapter_id", 0),
                    title=section["title"],
                    content=section["content_text"],
                    chapter_title=section.get("chapter_title", "")
                )
                count += 1
        return count
    
    def search_course(
        self,
        course_id: int,
        query: str,
        n_results: int = 5,
        chapter_id: Optional[int] = None
    ) -> List[Dict]:
        """
        Search course content semantically
        
        Args:
            course_id: Course to search
            query: Search query
            n_results: Max results
            chapter_id: Optional chapter filter
            
        Returns:
            List of relevant content chunks with metadata
        """
        collection_name = self._get_collection_name(course_id)
        
        where = None
        if chapter_id:
            where = {"chapter_id": chapter_id}
        
        results = self.store.search(
            collection_name=collection_name,
            query=query,
            n_results=n_results,
            where=where
        )
        
        # Format results
        formatted = []
        for i, doc in enumerate(results["documents"]):
            formatted.append({
                "content": doc,
                "metadata": results["metadatas"][i] if results["metadatas"] else {},
                "relevance_score": 1 - results["distances"][i] if results["distances"] else 0
            })
        
        return formatted
    
    def get_context_for_question(
        self,
        course_id: int,
        question: str,
        section_id: Optional[int] = None,
        max_context_length: int = 3000
    ) -> str:
        """
        Get relevant context for answering a question
        
        Used by AI tutor for RAG
        
        Args:
            course_id: Course ID
            question: User's question
            section_id: Current section (for prioritization)
            max_context_length: Max characters to return
            
        Returns:
            Concatenated relevant content
        """
        # Search for relevant content
        results = self.search_course(
            course_id=course_id,
            query=question,
            n_results=5
        )
        
        # Build context, prioritizing current section
        context_parts = []
        total_length = 0
        
        # Sort by relevance, with current section boosted
        for result in sorted(
            results,
            key=lambda r: (
                r["metadata"].get("section_id") == section_id,
                r["relevance_score"]
            ),
            reverse=True
        ):
            content = result["content"]
            if total_length + len(content) > max_context_length:
                # Add partial content
                remaining = max_context_length - total_length
                if remaining > 100:
                    content_parts.append(content[:remaining] + "...")
                break
            
            context_parts.append(content)
            total_length += len(content)
        
        return "\n\n---\n\n".join(context_parts)
    
    def _split_into_chunks(
        self,
        text: str,
        max_chars: int = 1000,
        overlap: int = 100
    ) -> List[str]:
        """
        Split text into overlapping chunks
        
        Tries to split at paragraph boundaries
        """
        if len(text) <= max_chars:
            return [text]
        
        chunks = []
        paragraphs = text.split("\n\n")
        
        current_chunk = ""
        for para in paragraphs:
            if len(current_chunk) + len(para) + 2 <= max_chars:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                
                # Handle very long paragraphs
                if len(para) > max_chars:
                    # Split by sentences or fixed length
                    for i in range(0, len(para), max_chars - overlap):
                        chunk = para[i:i + max_chars]
                        chunks.append(chunk)
                else:
                    current_chunk = para + "\n\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks


# Singleton instance
vector_store = VectorStore()
course_vector_store = CourseVectorStore()
