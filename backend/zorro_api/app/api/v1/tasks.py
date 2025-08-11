"""
Task status and management endpoints
"""

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.database import get_db
from app.schemas.task import TaskStatusResponse, TaskCancelResponse
from app.services.task_service import TaskService
from app.services.auth_service import get_current_user
from app.models.user import User

router = APIRouter()
logger = structlog.get_logger()


@router.get("/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Check the status of a long-running task.
    
    Status values:
    - pending: Task is queued
    - processing: Task is being processed
    - completed: Task finished successfully
    - failed: Task failed after retries
    """
    service = TaskService(db)
    task = await service.get_task_by_id(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Calculate position in queue if pending
    position_in_queue = None
    if task.status == "pending":
        position_in_queue = await service.get_queue_position(task_id)
    
    return TaskStatusResponse(
        id=task.id,
        type=task.type,
        status=task.status,
        result=task.result,
        error=task.error,
        created_at=task.created_at,
        started_at=task.started_at,
        completed_at=task.completed_at,
        position_in_queue=position_in_queue,
        provider_used=task.provider_used,
    )


@router.delete("/{task_id}", response_model=TaskCancelResponse)
async def cancel_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Cancel a pending or processing task.
    Only pending tasks can be reliably cancelled.
    """
    service = TaskService(db)
    task = await service.get_task_by_id(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if task.status not in ["pending", "processing"]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot cancel task with status: {task.status}",
        )
    
    success = await service.cancel_task(task_id)
    
    if success:
        logger.info(
            "Task cancelled",
            task_id=str(task_id),
            user_id=str(current_user.id),
        )
        return TaskCancelResponse(
            status="cancelled",
            message="Task cancelled successfully",
        )
    else:
        raise HTTPException(
            status_code=500,
            detail="Failed to cancel task",
        )