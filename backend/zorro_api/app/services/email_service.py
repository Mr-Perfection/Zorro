"""
Email service for sending reports
"""

from typing import Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
import structlog

from app.models.task import Task
from app.models.subscription import Subscription
from app.models.report import UserReport

logger = structlog.get_logger()


class EmailService:
    """Service for email operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_pending_email_count(
        self,
        test_mode: bool = False,
        limit: Optional[int] = None
    ) -> int:
        """Get count of emails to send"""
        # Count active subscriptions
        query = select(func.count()).select_from(Subscription).where(
            and_(
                Subscription.is_paused == False,
                Subscription.email_enabled == True
            )
        )
        
        result = await self.db.execute(query)
        count = result.scalar() or 0
        
        if limit and count > limit:
            return limit
        
        return count
    
    async def create_email_batch_task(
        self,
        test_mode: bool = False,
        limit: Optional[int] = None
    ) -> Task:
        """Create task for email batch processing"""
        task = Task(
            type="email_batch",
            status="pending",
            payload={
                "test_mode": test_mode,
                "limit": limit,
                "created_at": datetime.utcnow().isoformat()
            }
        )
        self.db.add(task)
        await self.db.commit()
        return task