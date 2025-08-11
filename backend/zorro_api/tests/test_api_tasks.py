"""
Tests for tasks API endpoints
"""

import pytest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch, AsyncMock
from uuid import uuid4

from app.models.task import Task


@pytest.mark.asyncio
class TestTasksAPI:
    """Test tasks API endpoints"""
    
    async def test_get_tasks_list(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/tasks"""
        # Create test tasks
        tasks_data = [
            Task(type="report_generation", status="pending", 
                 payload={"symbol": "NVDA"}),
            Task(type="report_generation", status="processing",
                 payload={"symbol": "AAPL"}, started_at=datetime.now(timezone.utc)),
            Task(type="email_notification", status="completed",
                 payload={"email": "test@example.com"}, 
                 completed_at=datetime.now(timezone.utc)),
            Task(type="report_generation", status="failed",
                 payload={"symbol": "TSLA"}, error="API error",
                 completed_at=datetime.now(timezone.utc))
        ]
        
        for task in tasks_data:
            async_db_session.add(task)
        await async_db_session.commit()
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/tasks")
        
        assert response.status_code == 200
        data = response.json()
        assert "tasks" in data
        assert len(data["tasks"]) == 4
        assert data["total"] == 4
    
    async def test_get_tasks_by_status(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/tasks with status filter"""
        # Create tasks with different statuses
        pending_task = Task(type="report_generation", status="pending", payload={})
        processing_task = Task(type="report_generation", status="processing", payload={})
        completed_task = Task(type="report_generation", status="completed", payload={})
        
        async_db_session.add(pending_task)
        async_db_session.add(processing_task)
        async_db_session.add(completed_task)
        await async_db_session.commit()
        
        # Test pending filter
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/tasks?status=pending")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["tasks"]) == 1
        assert data["tasks"][0]["status"] == "pending"
        
        # Test processing filter
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/tasks?status=processing")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["tasks"]) == 1
        assert data["tasks"][0]["status"] == "processing"
    
    async def test_get_tasks_by_type(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/tasks with type filter"""
        # Create tasks with different types
        report_task = Task(type="report_generation", status="pending", payload={})
        email_task = Task(type="email_notification", status="pending", payload={})
        
        async_db_session.add(report_task)
        async_db_session.add(email_task)
        await async_db_session.commit()
        
        # Test type filter
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/tasks?type=report_generation")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["tasks"]) == 1
        assert data["tasks"][0]["type"] == "report_generation"
    
    async def test_get_task_by_id(self, async_client, async_db_session, mock_user, mock_task):
        """Test GET /api/v1/tasks/{task_id}"""
        async_db_session.add(mock_task)
        await async_db_session.commit()
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.get(f"/api/v1/tasks/{mock_task.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(mock_task.id)
        assert data["type"] == mock_task.type
        assert data["status"] == mock_task.status
        assert data["payload"] == mock_task.payload
    
    async def test_get_task_not_found(self, async_client, mock_user):
        """Test GET /api/v1/tasks/{task_id} with non-existent ID"""
        fake_id = uuid4()
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.get(f"/api/v1/tasks/{fake_id}")
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Task not found"
    
    async def test_create_task(self, async_client, async_db_session, mock_user):
        """Test POST /api/v1/tasks"""
        task_data = {
            "type": "report_generation",
            "payload": {"symbol": "NVDA"}
        }
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.post("/api/v1/tasks", json=task_data)
        
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["type"] == "report_generation"
        assert data["status"] == "pending"
        assert data["payload"]["symbol"] == "NVDA"
    
    async def test_create_task_with_schedule(self, async_client, async_db_session, mock_user):
        """Test POST /api/v1/tasks with scheduled time"""
        future_time = datetime.now(timezone.utc) + timedelta(hours=1)
        task_data = {
            "type": "email_notification",
            "payload": {"email": "test@example.com"},
            "scheduled_for": future_time.isoformat()
        }
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.post("/api/v1/tasks", json=task_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["scheduled_for"] is not None
    
    async def test_cancel_task(self, async_client, async_db_session, mock_user):
        """Test DELETE /api/v1/tasks/{task_id}"""
        # Create a pending task
        task = Task(
            type="report_generation",
            status="pending",
            payload={"symbol": "NVDA"}
        )
        async_db_session.add(task)
        await async_db_session.commit()
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.delete(f"/api/v1/tasks/{task.id}")
        
        assert response.status_code == 200
        
        # Verify task was cancelled
        await async_db_session.refresh(task)
        assert task.status == "cancelled"
    
    async def test_cancel_processing_task_fails(self, async_client, async_db_session, mock_user):
        """Test DELETE /api/v1/tasks/{task_id} fails for processing task"""
        # Create a processing task
        task = Task(
            type="report_generation",
            status="processing",
            payload={"symbol": "NVDA"},
            started_at=datetime.now(timezone.utc)
        )
        async_db_session.add(task)
        await async_db_session.commit()
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.delete(f"/api/v1/tasks/{task.id}")
        
        assert response.status_code == 400
        assert "Cannot cancel task in processing status" in response.json()["detail"]
    
    async def test_retry_failed_task(self, async_client, async_db_session, mock_user):
        """Test POST /api/v1/tasks/{task_id}/retry"""
        # Create a failed task
        task = Task(
            type="report_generation",
            status="failed",
            payload={"symbol": "NVDA"},
            attempt_count=3,
            max_attempts=3,
            error="Previous error",
            completed_at=datetime.now(timezone.utc)
        )
        async_db_session.add(task)
        await async_db_session.commit()
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.post(f"/api/v1/tasks/{task.id}/retry")
        
        assert response.status_code == 200
        
        # Verify task was reset for retry
        await async_db_session.refresh(task)
        assert task.status == "pending"
        assert task.attempt_count == 0
        assert task.error is None
        assert task.completed_at is None
    
    async def test_retry_non_failed_task_fails(self, async_client, async_db_session, mock_user):
        """Test POST /api/v1/tasks/{task_id}/retry fails for non-failed task"""
        # Create a completed task
        task = Task(
            type="report_generation",
            status="completed",
            payload={"symbol": "NVDA"},
            completed_at=datetime.now(timezone.utc)
        )
        async_db_session.add(task)
        await async_db_session.commit()
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.post(f"/api/v1/tasks/{task.id}/retry")
        
        assert response.status_code == 400
        assert "Can only retry failed tasks" in response.json()["detail"]
    
    async def test_get_task_stats(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/tasks/stats"""
        # Create tasks with various statuses
        statuses = ["pending", "pending", "processing", "completed", "completed", "completed", "failed"]
        for status in statuses:
            task = Task(type="report_generation", status=status, payload={})
            async_db_session.add(task)
        await async_db_session.commit()
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/tasks/stats")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 7
        assert data["pending"] == 2
        assert data["processing"] == 1
        assert data["completed"] == 3
        assert data["failed"] == 1
    
    async def test_bulk_create_tasks(self, async_client, async_db_session, mock_user):
        """Test POST /api/v1/tasks/bulk"""
        tasks_data = [
            {
                "type": "report_generation",
                "payload": {"symbol": "NVDA"}
            },
            {
                "type": "report_generation",
                "payload": {"symbol": "AAPL"}
            },
            {
                "type": "email_notification",
                "payload": {"email": "test@example.com"}
            }
        ]
        
        with patch("app.api.v1.tasks.get_current_user", return_value=mock_user):
            response = await async_client.post("/api/v1/tasks/bulk", json=tasks_data)
        
        assert response.status_code == 201
        data = response.json()
        assert "created" in data
        assert len(data["created"]) == 3
        assert all("id" in task for task in data["created"])