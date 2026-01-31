"""
UniSphere AI - Main FastAPI Application

AI-enabled academic platform for remote learning, coaching, and research
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import json
import time
from pathlib import Path
import requests

from app.config import settings
from app.database import engine, Base
# Import all models for table creation
from app.models import user, course, enrollment, progress, assessment

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-enabled academic platform for remote learning, coaching, and research",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables (use Alembic migrations in production)
@app.on_event("startup")
async def startup():
    """Initialize app on startup"""
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    print(f"[OK] {settings.APP_NAME} v{settings.APP_VERSION} started")
    db_display = settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else settings.DATABASE_URL
    print(f"[DB] Database: {db_display}")
    print(f"[AI] Provider: {settings.AI_PROVIDER}")


# Debug logging (from original implementation)
_LOG_PATH = Path("C:/Users/hp/Desktop/re/UniSphere_Fullstack_Merged/.cursor/debug.log")
_LOG_ENDPOINT = "http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92"


def _log_event(message: str, data: dict, hypothesis_id: str) -> None:
    """Log event for debugging"""
    payload = {
        "sessionId": "debug-session",
        "runId": "phase-1",
        "hypothesisId": hypothesis_id,
        "location": "backend/app/main.py",
        "message": message,
        "data": data,
        "timestamp": int(time.time() * 1000),
    }
    try:
        _LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with _LOG_PATH.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload) + "\n")
    except Exception:
        pass
    try:
        requests.post(_LOG_ENDPOINT, json=payload, timeout=0.3)
    except Exception:
        pass


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests"""
    path = request.url.path
    method = request.method
    origin = request.headers.get("origin")
    
    # Special logging for auth/register
    if "/auth/register" in path:
        _log_event(
            "AUTH REGISTER REQUEST",
            {"method": method, "path": path, "origin": origin, "content_type": request.headers.get("content-type")},
            "H-A",
        )
    
    # Log OPTIONS preflight requests (CORS check)
    if method == "OPTIONS":
        _log_event(
            "CORS PREFLIGHT",
            {"path": path, "origin": origin, "request_method": request.headers.get("access-control-request-method")},
            "H-B",
        )
    
    _log_event(
        "request start",
        {"method": method, "path": path, "origin": origin},
        "H-MAIN",
    )
    
    try:
        response = await call_next(request)
    except Exception as e:
        _log_event(
            "REQUEST EXCEPTION",
            {"method": method, "path": path, "error": str(e), "error_type": type(e).__name__},
            "H-A",
        )
        raise
    
    # Log response for auth/register
    if "/auth/register" in path:
        _log_event(
            "AUTH REGISTER RESPONSE",
            {"status": response.status_code, "cors_origin": response.headers.get("access-control-allow-origin")},
            "H-A",
        )
    
    _log_event(
        "request end",
        {
            "method": method,
            "path": path,
            "status": response.status_code,
            "cors_origin": response.headers.get("access-control-allow-origin"),
        },
        "H-MAIN",
    )
    return response


# Health check
@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "ai_provider": settings.AI_PROVIDER,
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",  # TODO: Actual DB health check
        "ai": "configured" if settings.ANTHROPIC_API_KEY or settings.OPENAI_API_KEY else "not configured",
    }


# Legacy endpoints (from original implementation) - will be replaced
@app.get("/student/progress")
def student_progress():
    """Legacy student progress endpoint"""
    _log_event("student_progress called", {}, "H-LEGACY")
    return {"completion": 75, "course": "AI Fundamentals"}


@app.get("/coach/flags")
def coach_flags():
    """Legacy coach flags endpoint"""
    _log_event("coach_flags called", {}, "H-LEGACY")
    return {"pending": 3}


# Import and include routers
from app.routers import (
    auth_router, 
    ai_router, 
    course_router,
    learning_router,
    progress_router,
    assessment_router,
    tutor_router,
    coaching_router,
    research_router,
    collaboration_router,
    analytics_router
)

# API v1 routers
app.include_router(auth_router)
app.include_router(course_router)
app.include_router(ai_router)
app.include_router(learning_router)
app.include_router(progress_router)
app.include_router(assessment_router)
app.include_router(tutor_router)
app.include_router(coaching_router)
app.include_router(research_router)
app.include_router(collaboration_router)
app.include_router(analytics_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
