"""
Task schemas
"""

from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel
from uuid import UUID


class TaskStatusResponse(BaseModel):
    """Task status response"""
    id: UUID
    type: str
    status: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    position_in_queue: Optional[int] = None
    provider_used: Optional[str] = None


class TaskCancelResponse(BaseModel):
    """Task cancellation response"""
    status: str
    message: str