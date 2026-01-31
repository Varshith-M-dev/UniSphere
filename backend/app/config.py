"""
Application configuration and settings

Uses pydantic-settings for environment variable management
"""

from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # App
    APP_NAME: str = "UniSphere AI"
    APP_VERSION: str = "0.2.0"
    DEBUG: bool = False
    
    # Supabase Configuration
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None  # anon/public key
    SUPABASE_SERVICE_KEY: Optional[str] = None  # service role key (backend only)
    
    # Database - supports both local PostgreSQL and Supabase
    # For Supabase: postgresql://postgres:[password]@db.[project-ref].supabase.co:5432/postgres
    # For local: postgresql://unisphere:unisphere@localhost:5432/unisphere
    # For SQLite (dev): sqlite:///./unisphere.db
    DATABASE_URL: str = "sqlite:///./unisphere.db"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"  # CHANGE THIS!
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # AI/LLM
    ANTHROPIC_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    AI_PROVIDER: str = "anthropic"  # anthropic, openai
    AI_MODEL: str = "claude-3-sonnet-20240229"
    AI_MAX_TOKENS: int = 2048
    AI_TEMPERATURE: float = 0.7
    
    # Vector Database (ChromaDB for RAG)
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    
    # Storage - Supabase Storage or S3
    STORAGE_PROVIDER: str = "supabase"  # supabase, s3
    S3_BUCKET: Optional[str] = None
    S3_REGION: Optional[str] = "us-east-1"
    S3_ACCESS_KEY: Optional[str] = None
    S3_SECRET_KEY: Optional[str] = None
    
    # Redis (for caching and rate limiting)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
    ]
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    AI_RATE_LIMIT_PER_HOUR: int = 100
    
    # Email (for notifications)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    
    # Feature Flags
    ENABLE_AI_QUIZ_GENERATION: bool = True
    ENABLE_PROGRESS_TRACKING: bool = True
    ENABLE_ADAPTIVE_LEARNING: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
