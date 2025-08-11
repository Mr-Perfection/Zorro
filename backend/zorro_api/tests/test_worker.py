"""
Tests for the report worker with PostgreSQL task queue
"""

import pytest
import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from uuid import uuid4

from worker.report_worker import ReportWorker
from app.models.task import Task
from app.models.report import Report


@pytest.mark.asyncio
class TestReportWorker:
    """Test report worker functionality"""
    
    @pytest.fixture
    def worker(self):
        """Create worker instance"""
        with patch.dict("os.environ", {
            "DATABASE_URL": "postgresql://test:test@localhost/test",
            "OPENAI_API_KEY": "test-key",
            "ANTHROPIC_API_KEY": "test-key"
        }):
            worker = ReportWorker()
            worker.db = AsyncMock()
            worker.llm_service = AsyncMock()
            worker.stock_service = AsyncMock()
            return worker
    
    async def test_claim_task_success(self, worker, async_db_session):
        """Test claiming a pending task"""
        # Create a pending task
        task = Task(
            type="report_generation",
            status="pending",
            payload={"symbol": "NVDA"},
            scheduled_for=datetime.now(timezone.utc) - timedelta(minutes=1)
        )
        async_db_session.add(task)
        await async_db_session.commit()
        
        # Mock the query result
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = task
        worker.db.execute = AsyncMock(return_value=mock_result)
        
        claimed_task = await worker.claim_next_task()
        
        assert claimed_task is not None
        assert claimed_task.id == task.id
        assert claimed_task.status == "pending"  # Will be updated to processing
    
    async def test_claim_task_none_available(self, worker):
        """Test claiming when no tasks are available"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        worker.db.execute = AsyncMock(return_value=mock_result)
        
        claimed_task = await worker.claim_next_task()
        
        assert claimed_task is None
    
    async def test_process_report_generation_success(self, worker):
        """Test successful report generation"""
        task = Task(
            id=uuid4(),
            type="report_generation",
            status="processing",
            payload={"symbol": "NVDA"},
            attempt_count=0
        )
        
        # Mock stock service
        worker.stock_service.get_stock_data = AsyncMock(return_value={
            "symbol": "NVDA",
            "price": 482.37,
            "volume": "45.2M",
            "pe_ratio": 65.3
        })
        
        # Mock LLM service
        worker.llm_service.generate_analysis = AsyncMock(return_value={
            "provider": "openai",
            "symbol": "NVDA",
            "recommendation": "BUY",
            "confidence_score": 85,
            "executive_summary": "Strong buy",
            "fundamental_analysis": "Excellent",
            "technical_analysis": "Bullish",
            "sentiment_analysis": "Positive",
            "risk_assessment": "Low",
            "key_factors": ["AI growth"],
            "entry_points": [480.0],
            "exit_points": [520.0],
            "stop_loss": 470.0
        })
        
        # Mock database operations
        worker.db.add = AsyncMock()
        worker.db.commit = AsyncMock()
        worker.db.refresh = AsyncMock()
        
        # Mock existing report check
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        worker.db.execute = AsyncMock(return_value=mock_result)
        
        await worker.process_report_generation(task)
        
        # Verify task was updated
        assert task.status == "completed"
        assert task.completed_at is not None
        assert task.result is not None
        assert task.result["recommendation"] == "BUY"
        
        # Verify report was created
        worker.db.add.assert_called_once()
        worker.db.commit.assert_called()
    
    async def test_process_report_generation_existing_report(self, worker):
        """Test report generation when report already exists"""
        task = Task(
            id=uuid4(),
            type="report_generation",
            status="processing",
            payload={"symbol": "NVDA"},
            attempt_count=0
        )
        
        # Mock existing report
        existing_report = Report(
            id=uuid4(),
            stock_symbol="NVDA",
            recommendation="HOLD",
            confidence_score=70,
            content={"existing": "report"}
        )
        
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = existing_report
        worker.db.execute = AsyncMock(return_value=mock_result)
        worker.db.commit = AsyncMock()
        
        await worker.process_report_generation(task)
        
        # Task should complete with existing report
        assert task.status == "completed"
        assert task.result["report_id"] == str(existing_report.id)
        assert task.result["existing"] is True
    
    async def test_process_report_generation_failure(self, worker):
        """Test report generation failure with retry"""
        task = Task(
            id=uuid4(),
            type="report_generation",
            status="processing",
            payload={"symbol": "NVDA"},
            attempt_count=1,
            max_attempts=3
        )
        
        # Mock stock service failure
        worker.stock_service.get_stock_data = AsyncMock(
            side_effect=Exception("Stock API error")
        )
        
        worker.db.commit = AsyncMock()
        
        await worker.process_report_generation(task)
        
        # Task should be marked for retry
        assert task.status == "pending"
        assert task.attempt_count == 2
        assert task.error == "Stock API error"
        assert task.scheduled_for > datetime.now(timezone.utc)
    
    async def test_process_report_generation_max_retries(self, worker):
        """Test report generation failure after max retries"""
        task = Task(
            id=uuid4(),
            type="report_generation",
            status="processing",
            payload={"symbol": "NVDA"},
            attempt_count=2,
            max_attempts=3
        )
        
        # Mock failure
        worker.stock_service.get_stock_data = AsyncMock(
            side_effect=Exception("Permanent failure")
        )
        
        worker.db.commit = AsyncMock()
        
        await worker.process_report_generation(task)
        
        # Task should be marked as failed
        assert task.status == "failed"
        assert task.attempt_count == 3
        assert task.error == "Permanent failure"
        assert task.completed_at is not None
    
    async def test_process_email_notification(self, worker):
        """Test email notification processing"""
        task = Task(
            id=uuid4(),
            type="email_notification",
            status="processing",
            payload={
                "user_id": str(uuid4()),
                "report_id": str(uuid4()),
                "email": "test@example.com"
            },
            attempt_count=0
        )
        
        # Mock email service
        worker.email_service = AsyncMock()
        worker.email_service.send_report = AsyncMock(return_value=True)
        
        worker.db.commit = AsyncMock()
        
        await worker.process_email_notification(task)
        
        # Verify task completed
        assert task.status == "completed"
        assert task.completed_at is not None
        worker.email_service.send_report.assert_called_once()
    
    async def test_run_forever_loop(self, worker):
        """Test the main worker loop"""
        # Create a flag to stop the loop after one iteration
        iteration_count = 0
        
        async def mock_claim_task():
            nonlocal iteration_count
            iteration_count += 1
            if iteration_count == 1:
                # Return a task on first iteration
                return Task(
                    id=uuid4(),
                    type="report_generation",
                    status="processing",
                    payload={"symbol": "TEST"}
                )
            else:
                # Return None to continue loop, but we'll stop it
                worker.shutdown_event.set()
                return None
        
        worker.claim_next_task = mock_claim_task
        worker.process_task = AsyncMock()
        
        # Run the worker for a short time
        worker.shutdown_event = asyncio.Event()
        
        # Start the worker
        worker_task = asyncio.create_task(worker.run_forever())
        
        # Wait a bit then stop
        await asyncio.sleep(0.1)
        worker.shutdown_event.set()
        
        # Wait for worker to finish
        await worker_task
        
        # Verify task was processed
        assert iteration_count > 0
        worker.process_task.assert_called_once()
    
    async def test_graceful_shutdown(self, worker):
        """Test graceful shutdown on signal"""
        worker.shutdown_event = asyncio.Event()
        
        # Simulate shutdown signal
        worker.handle_shutdown(None, None)
        
        assert worker.shutdown_event.is_set()
    
    async def test_process_task_router(self, worker):
        """Test task type routing"""
        # Test report generation routing
        report_task = Task(
            id=uuid4(),
            type="report_generation",
            status="processing",
            payload={"symbol": "NVDA"}
        )
        
        worker.process_report_generation = AsyncMock()
        await worker.process_task(report_task)
        worker.process_report_generation.assert_called_once_with(report_task)
        
        # Test email notification routing
        email_task = Task(
            id=uuid4(),
            type="email_notification",
            status="processing",
            payload={"email": "test@example.com"}
        )
        
        worker.process_email_notification = AsyncMock()
        await worker.process_task(email_task)
        worker.process_email_notification.assert_called_once_with(email_task)
        
        # Test unknown task type
        unknown_task = Task(
            id=uuid4(),
            type="unknown_type",
            status="processing",
            payload={}
        )
        
        worker.db.commit = AsyncMock()
        await worker.process_task(unknown_task)
        
        assert unknown_task.status == "failed"
        assert "Unknown task type" in unknown_task.error
    
    async def test_exponential_backoff(self, worker):
        """Test exponential backoff for retries"""
        task = Task(
            id=uuid4(),
            type="report_generation",
            status="processing",
            payload={"symbol": "TEST"},
            attempt_count=0,
            max_attempts=3
        )
        
        # Mock failure
        worker.stock_service.get_stock_data = AsyncMock(
            side_effect=Exception("Temporary error")
        )
        worker.db.commit = AsyncMock()
        
        # First retry - 1 minute delay
        await worker.process_report_generation(task)
        first_scheduled = task.scheduled_for
        assert task.attempt_count == 1
        
        # Second retry - 2 minutes delay
        task.status = "processing"
        await worker.process_report_generation(task)
        second_scheduled = task.scheduled_for
        assert task.attempt_count == 2
        
        # Verify exponential backoff
        assert second_scheduled > first_scheduled