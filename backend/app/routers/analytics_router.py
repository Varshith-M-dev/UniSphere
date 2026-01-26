"""
Analytics & Reporting API Router

Provides endpoints for:
- Learning analytics
- Research productivity
- Report generation
- Dashboard management

BRD Requirements: 8.6 Analytics & Reporting
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel
from datetime import date, datetime

from app.database import get_db
from app.models.user import User, UserRole
from app.models.analytics import (
    Report, ReportType, ReportFormat,
    Dashboard, TimeGranularity
)
from app.auth.auth_service import current_active_user
from app.services.analytics_service import (
    AnalyticsService, ReportingService, StreakService
)


router = APIRouter(prefix="/analytics", tags=["Analytics"])


# ==================== Schemas ====================

class DateRange(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class ReportRequest(BaseModel):
    report_type: ReportType
    user_id: Optional[int] = None
    course_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    format: ReportFormat = ReportFormat.JSON


class DashboardCreate(BaseModel):
    name: str
    description: Optional[str] = None
    widgets: Optional[List[dict]] = None
    layout: Optional[dict] = None


class DashboardUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    widgets: Optional[List[dict]] = None
    layout: Optional[dict] = None
    is_default: Optional[bool] = None


# ==================== User Analytics ====================

@router.get("/me/summary")
async def get_my_analytics_summary(
    days: int = Query(30, ge=7, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get analytics summary for current user
    
    BRD: Learning progress dashboards
    """
    service = AnalyticsService(db)
    summary = service.get_user_analytics_summary(current_user.id, days)
    
    return summary


@router.get("/me/today")
async def get_today_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get or compute today's metrics for current user
    """
    service = AnalyticsService(db)
    metrics = service.compute_user_metrics(current_user.id)
    
    return {
        "date": metrics.metric_date.isoformat(),
        "study_time_minutes": metrics.study_time_minutes,
        "sections_completed": metrics.sections_completed,
        "quiz_attempts": metrics.quiz_attempts,
        "quiz_avg_score": metrics.quiz_avg_score,
        "ai_interactions": metrics.ai_interactions,
        "messages_sent": metrics.messages_sent,
        "engagement_score": metrics.engagement_score,
        "progress_score": metrics.progress_score
    }


@router.get("/me/streak")
async def get_my_streak(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get current user's learning streak
    """
    service = StreakService(db)
    streak = service.get_streak(current_user.id)
    
    if not streak:
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "last_activity": None
        }
    
    return {
        "current_streak": streak.current_streak,
        "longest_streak": streak.longest_streak,
        "last_activity": streak.last_activity_date.isoformat() if streak.last_activity_date else None,
        "history": streak.streak_history or []
    }


@router.post("/me/activity")
async def record_activity(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Record user activity (updates streak)
    """
    service = StreakService(db)
    streak = service.update_streak(current_user.id)
    
    return {
        "current_streak": streak.current_streak,
        "longest_streak": streak.longest_streak
    }


@router.get("/users/{user_id}/summary")
async def get_user_analytics(
    user_id: int,
    days: int = Query(30, ge=7, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get analytics summary for a specific user (admin/lecturer only)
    """
    # Check permissions
    if current_user.role not in [UserRole.ADMIN, UserRole.LECTURER]:
        if current_user.id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized")
    
    service = AnalyticsService(db)
    summary = service.get_user_analytics_summary(user_id, days)
    
    return summary


# ==================== Course Analytics ====================

@router.get("/courses/{course_id}")
async def get_course_analytics(
    course_id: int,
    days: int = Query(30, ge=7, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get analytics for a course
    
    BRD: Learning outcome metrics
    """
    service = AnalyticsService(db)
    
    # Compute latest metrics
    metric = service.compute_course_metrics(course_id)
    
    return {
        "course_id": course_id,
        "date": metric.metric_date.isoformat(),
        "total_enrollments": metric.total_enrollments,
        "active_learners": metric.active_learners,
        "completions": metric.completions,
        "avg_completion_rate": metric.avg_completion_rate,
        "avg_quiz_score": metric.avg_quiz_score,
        "total_study_time": metric.total_study_time,
        "ai_questions_asked": metric.ai_questions_asked
    }


# ==================== Institutional Analytics ====================

@router.get("/institutional")
async def get_institutional_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get institution-wide analytics (admin only)
    
    BRD: Institutional reports
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = AnalyticsService(db)
    metrics = service.compute_institutional_metrics()
    
    return {
        "date": metrics.metric_date.isoformat(),
        "users": {
            "total": metrics.total_users,
            "students": metrics.student_count,
            "lecturers": metrics.lecturer_count,
            "researchers": metrics.researcher_count,
            "admins": metrics.admin_count
        },
        "learning": {
            "total_courses": metrics.total_courses,
            "total_enrollments": metrics.total_enrollments
        },
        "research": {
            "total_projects": metrics.total_research_projects
        },
        "collaboration": {
            "active_rooms": metrics.active_rooms,
            "total_messages": metrics.total_messages
        },
        "ai_usage": {
            "total_interactions": metrics.total_ai_interactions
        }
    }


# ==================== Reports ====================

@router.post("/reports")
async def generate_report(
    request: ReportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Generate a report
    
    BRD: Export reports (PDF/CSV)
    """
    service = ReportingService(db)
    
    try:
        if request.report_type == ReportType.STUDENT_PROGRESS:
            if not request.user_id:
                request.user_id = current_user.id
            
            # Check authorization
            if current_user.role not in [UserRole.ADMIN, UserRole.LECTURER]:
                if current_user.id != request.user_id:
                    raise HTTPException(status_code=403, detail="Not authorized")
            
            report = service.generate_student_progress_report(
                user_id=request.user_id,
                generated_by=current_user.id,
                start_date=request.start_date,
                end_date=request.end_date,
                format=request.format
            )
        
        elif request.report_type == ReportType.COURSE_ANALYTICS:
            if not request.course_id:
                raise HTTPException(status_code=400, detail="course_id required")
            
            report = service.generate_course_analytics_report(
                course_id=request.course_id,
                generated_by=current_user.id,
                start_date=request.start_date,
                end_date=request.end_date
            )
        
        elif request.report_type == ReportType.INSTITUTIONAL:
            if current_user.role != UserRole.ADMIN:
                raise HTTPException(status_code=403, detail="Admin access required")
            
            report = service.generate_institutional_report(
                generated_by=current_user.id,
                start_date=request.start_date,
                end_date=request.end_date
            )
        
        else:
            raise HTTPException(status_code=400, detail="Unsupported report type")
        
        return {
            "report_id": report.id,
            "title": report.title,
            "type": report.report_type,
            "format": report.format,
            "is_ready": report.is_ready,
            "summary": report.summary_data,
            "created_at": report.created_at.isoformat()
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/reports")
async def list_reports(
    report_type: Optional[ReportType] = None,
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    List generated reports
    """
    query = db.query(Report).filter(
        Report.generated_by == current_user.id
    )
    
    if report_type:
        query = query.filter(Report.report_type == report_type)
    
    reports = query.order_by(Report.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": r.id,
            "title": r.title,
            "type": r.report_type,
            "format": r.format,
            "is_ready": r.is_ready,
            "created_at": r.created_at.isoformat()
        }
        for r in reports
    ]


@router.get("/reports/{report_id}")
async def get_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get a specific report with data
    """
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.generated_by == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return {
        "id": report.id,
        "title": report.title,
        "type": report.report_type,
        "format": report.format,
        "parameters": report.parameters,
        "summary_data": report.summary_data,
        "is_ready": report.is_ready,
        "created_at": report.created_at.isoformat(),
        "completed_at": report.completed_at.isoformat() if report.completed_at else None
    }


@router.get("/reports/{report_id}/export")
async def export_report(
    report_id: int,
    format: ReportFormat = ReportFormat.CSV,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Export report as CSV/JSON
    """
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.generated_by == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    service = ReportingService(db)
    
    if format == ReportFormat.CSV:
        csv_content = service.export_report_csv(report_id)
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=report_{report_id}.csv"
            }
        )
    else:
        return report.summary_data


# ==================== Dashboards ====================

@router.post("/dashboards")
async def create_dashboard(
    dashboard_data: DashboardCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Create a custom dashboard
    """
    dashboard = Dashboard(
        user_id=current_user.id,
        name=dashboard_data.name,
        description=dashboard_data.description,
        widgets=dashboard_data.widgets or [],
        layout=dashboard_data.layout
    )
    
    db.add(dashboard)
    db.commit()
    db.refresh(dashboard)
    
    return {
        "id": dashboard.id,
        "name": dashboard.name,
        "created_at": dashboard.created_at.isoformat()
    }


@router.get("/dashboards")
async def list_dashboards(
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    List user's dashboards
    """
    dashboards = db.query(Dashboard).filter(
        Dashboard.user_id == current_user.id
    ).order_by(Dashboard.is_default.desc(), Dashboard.name).all()
    
    return [
        {
            "id": d.id,
            "name": d.name,
            "description": d.description,
            "is_default": d.is_default,
            "widget_count": len(d.widgets or []),
            "updated_at": d.updated_at.isoformat()
        }
        for d in dashboards
    ]


@router.get("/dashboards/{dashboard_id}")
async def get_dashboard(
    dashboard_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Get a specific dashboard with configuration
    """
    dashboard = db.query(Dashboard).filter(
        Dashboard.id == dashboard_id,
        Dashboard.user_id == current_user.id
    ).first()
    
    if not dashboard:
        raise HTTPException(status_code=404, detail="Dashboard not found")
    
    return {
        "id": dashboard.id,
        "name": dashboard.name,
        "description": dashboard.description,
        "is_default": dashboard.is_default,
        "widgets": dashboard.widgets,
        "layout": dashboard.layout,
        "created_at": dashboard.created_at.isoformat(),
        "updated_at": dashboard.updated_at.isoformat()
    }


@router.put("/dashboards/{dashboard_id}")
async def update_dashboard(
    dashboard_id: int,
    dashboard_data: DashboardUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Update a dashboard
    """
    dashboard = db.query(Dashboard).filter(
        Dashboard.id == dashboard_id,
        Dashboard.user_id == current_user.id
    ).first()
    
    if not dashboard:
        raise HTTPException(status_code=404, detail="Dashboard not found")
    
    for field, value in dashboard_data.dict(exclude_unset=True).items():
        setattr(dashboard, field, value)
    
    db.commit()
    db.refresh(dashboard)
    
    return {"message": "Dashboard updated", "dashboard_id": dashboard.id}


@router.delete("/dashboards/{dashboard_id}")
async def delete_dashboard(
    dashboard_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(current_active_user)
):
    """
    Delete a dashboard
    """
    dashboard = db.query(Dashboard).filter(
        Dashboard.id == dashboard_id,
        Dashboard.user_id == current_user.id
    ).first()
    
    if not dashboard:
        raise HTTPException(status_code=404, detail="Dashboard not found")
    
    db.delete(dashboard)
    db.commit()
    
    return {"message": "Dashboard deleted"}
