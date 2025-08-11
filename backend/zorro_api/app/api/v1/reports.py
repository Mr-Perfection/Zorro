"""
Report generation and retrieval endpoints
"""

from typing import Optional, List
from uuid import UUID
from datetime import date, datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.database import get_db
from app.schemas.report import (
    ReportCreate,
    ReportResponse,
    ReportListResponse,
    NeededReportsResponse,
)
from app.services.report_service import ReportService
from app.services.auth_service import get_current_user
from app.models.user import User

router = APIRouter()
logger = structlog.get_logger()


@router.post("/generate", response_model=dict)
async def generate_report(
    request: ReportCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Submit a report generation task for processing.
    Returns immediately with a task ID.
    Processing time: 5-30 minutes.
    """
    service = ReportService(db)
    
    # Check if user already has a report for this symbol today
    existing_report = await service.get_user_report_for_today(request.symbol, current_user.id)
    if existing_report:
        return {
            "status": "exists",
            "report_id": str(existing_report.id),
            "message": "You already have a report for this symbol today",
        }
    
    # Create task for report generation
    task = await service.create_generation_task(request.symbol, current_user.id)
    
    logger.info(
        "Report generation task created",
        task_id=str(task.id),
        symbol=request.symbol,
        user_id=str(current_user.id),
    )
    
    return {
        "status": "queued",
        "task_id": str(task.id),
        "message": "Report generation started",
        "estimated_time_minutes": 30,
    }


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Retrieve a generated report by ID.
    """
    service = ReportService(db)
    report = await service.get_report_by_id(report_id)
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Check if user has access to this report
    if not await service.user_has_access(current_user.id, report):
        raise HTTPException(status_code=403, detail="Access denied")
    
    return ReportResponse.from_orm(report)


@router.get("/", response_model=ReportListResponse)
async def list_reports(
    symbol: Optional[str] = Query(None, description="Filter by stock symbol"),
    start_date: Optional[date] = Query(None, description="Start date"),
    end_date: Optional[date] = Query(None, description="End date"),
    limit: int = Query(10, ge=1, le=100, description="Number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get all reports for the authenticated user.
    """
    service = ReportService(db)
    
    reports, total = await service.list_user_reports(
        user_id=current_user.id,
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    
    return ReportListResponse(
        reports=reports,
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/needed", response_model=NeededReportsResponse)
async def get_needed_reports(
    api_key: str = Query(..., description="Cron API key"),
    db: AsyncSession = Depends(get_db),
):
    """
    Returns list of unique symbols that need report generation.
    Used by cron job for daily report generation.
    Protected by API key.
    """
    # Verify cron API key
    from app.config import settings
    if api_key != settings.cron_api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    service = ReportService(db)
    symbols = await service.get_symbols_needing_reports()
    
    return NeededReportsResponse(
        symbols=symbols,
        count=len(symbols),
        date=date.today().isoformat(),
    )