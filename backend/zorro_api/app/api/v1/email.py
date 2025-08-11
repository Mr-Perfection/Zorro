"""
Email service endpoints
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.database import get_db
from app.schemas.email import SendDailyRequest, SendDailyResponse
from app.services.email_service import EmailService
from app.config import settings

router = APIRouter()
logger = structlog.get_logger()


@router.post("/send-daily", response_model=SendDailyResponse)
async def send_daily_reports(
    request: SendDailyRequest = SendDailyRequest(),
    x_api_key: str = Header(..., description="Cron API key"),
    db: AsyncSession = Depends(get_db),
):
    """
    Triggers daily email send to all active subscribers.
    Protected by API key for cron job use.
    
    This endpoint should be called by EventBridge/cron at 8 AM EST.
    """
    # Verify cron API key
    if x_api_key != settings.cron_api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    service = EmailService(db)
    
    try:
        # Get count of emails to send
        email_count = await service.get_pending_email_count(
            test_mode=request.test_mode,
            limit=request.limit,
        )
        
        # Create task for email batch processing
        task = await service.create_email_batch_task(
            test_mode=request.test_mode,
            limit=request.limit,
        )
        
        logger.info(
            "Email batch task created",
            task_id=str(task.id),
            email_count=email_count,
            test_mode=request.test_mode,
        )
        
        return SendDailyResponse(
            status="success",
            emails_queued=email_count,
            estimated_completion_minutes=max(1, email_count // 100),  # ~100 emails/minute
            task_id=str(task.id),
        )
        
    except Exception as e:
        logger.error(
            "Failed to create email batch task",
            error=str(e),
            test_mode=request.test_mode,
        )
        raise HTTPException(
            status_code=500,
            detail="Failed to initiate email batch",
        )