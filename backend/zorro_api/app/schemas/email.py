"""
Email schemas
"""

from typing import Optional
from pydantic import BaseModel, Field


class SendDailyRequest(BaseModel):
    """Request to send daily emails"""
    test_mode: bool = Field(False, description="Test mode (don't actually send)")
    limit: Optional[int] = Field(None, description="Limit number of emails to send")


class SendDailyResponse(BaseModel):
    """Response for daily email send"""
    status: str
    emails_queued: int
    estimated_completion_minutes: int
    task_id: str