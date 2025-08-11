"""
Task management service
"""

from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
import structlog

from app.models.task import Task

logger = structlog.get_logger()


class TaskService:
    """Service for task operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_task_by_id(self, task_id: UUID) -> Optional[Task]:
        """Get task by ID"""
        result = await self.db.execute(
            select(Task).where(Task.id == task_id)
        )
        return result.scalar_one_or_none()
    
    async def get_queue_position(self, task_id: UUID) -> int:
        """Get position of task in queue"""
        # Count pending tasks created before this one
        result = await self.db.execute(
            select(func.count()).select_from(Task).where(
                and_(
                    Task.status == "pending",
                    Task.created_at < select(Task.created_at).where(
                        Task.id == task_id
                    ).scalar_subquery()
                )
            )
        )
        position = result.scalar() or 0
        return position + 1  # 1-indexed position
    
    async def cancel_task(self, task_id: UUID) -> bool:
        """Cancel a pending or processing task"""
        task = await self.get_task_by_id(task_id)
        if not task:
            return False
        
        if task.status in ["pending", "processing"]:
            task.status = "cancelled"
            task.error = "Cancelled by user"
            await self.db.commit()
            return True
        
        return False