"""
Tests for database models
"""

import pytest
from datetime import datetime, date, timezone
from uuid import uuid4
from sqlalchemy.exc import IntegrityError

from app.models.user import User, Profile
from app.models.subscription import Subscription
from app.models.report import Report, UserReport
from app.models.task import Task


@pytest.mark.asyncio
class TestUserModel:
    """Test User model"""
    
    async def test_create_user(self, async_db_session):
        """Test creating a user"""
        user = User(
            email="test@example.com",
            provider="email"
        )
        async_db_session.add(user)
        await async_db_session.commit()
        
        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.provider == "email"
        assert user.created_at is not None
    
    async def test_user_unique_email(self, async_db_session):
        """Test email uniqueness constraint"""
        user1 = User(email="test@example.com", provider="email")
        user2 = User(email="test@example.com", provider="google")
        
        async_db_session.add(user1)
        await async_db_session.commit()
        
        async_db_session.add(user2)
        with pytest.raises(IntegrityError):
            await async_db_session.commit()
    
    async def test_user_repr(self):
        """Test user string representation"""
        user = User(email="test@example.com", provider="email")
        assert str(user) == "<User test@example.com>"


@pytest.mark.asyncio
class TestProfileModel:
    """Test Profile model"""
    
    async def test_create_profile(self, async_db_session, mock_user):
        """Test creating a profile"""
        async_db_session.add(mock_user)
        await async_db_session.commit()
        
        profile = Profile(
            user_id=mock_user.id,
            persona_type="ambitious_professional"
        )
        async_db_session.add(profile)
        await async_db_session.commit()
        
        assert profile.id is not None
        assert profile.user_id == mock_user.id
        assert profile.persona_type == "ambitious_professional"
        assert profile.created_at is not None
    
    async def test_profile_one_to_one(self, async_db_session, mock_user):
        """Test one-to-one relationship with user"""
        async_db_session.add(mock_user)
        await async_db_session.commit()
        
        profile1 = Profile(user_id=mock_user.id)
        async_db_session.add(profile1)
        await async_db_session.commit()
        
        # Try to create second profile for same user
        profile2 = Profile(user_id=mock_user.id)
        async_db_session.add(profile2)
        with pytest.raises(IntegrityError):
            await async_db_session.commit()


@pytest.mark.asyncio
class TestSubscriptionModel:
    """Test Subscription model"""
    
    async def test_create_subscription(self, async_db_session, mock_user):
        """Test creating a subscription"""
        async_db_session.add(mock_user)
        await async_db_session.commit()
        
        subscription = Subscription(
            user_id=mock_user.id,
            stock_symbol="NVDA",
            email_enabled=True
        )
        async_db_session.add(subscription)
        await async_db_session.commit()
        
        assert subscription.id is not None
        assert subscription.stock_symbol == "NVDA"
        assert subscription.is_paused is False
        assert subscription.email_enabled is True
    
    async def test_subscription_defaults(self, async_db_session, mock_user):
        """Test subscription default values"""
        async_db_session.add(mock_user)
        await async_db_session.commit()
        
        subscription = Subscription(
            user_id=mock_user.id,
            stock_symbol="AAPL"
        )
        async_db_session.add(subscription)
        await async_db_session.commit()
        
        assert subscription.is_paused is False
        assert subscription.email_enabled is True
    
    async def test_subscription_repr(self, mock_user):
        """Test subscription string representation"""
        subscription = Subscription(
            user_id=mock_user.id,
            stock_symbol="TSLA"
        )
        assert f"<Subscription {mock_user.id} TSLA>" == str(subscription)


@pytest.mark.asyncio
class TestReportModel:
    """Test Report model"""
    
    async def test_create_report(self, async_db_session):
        """Test creating a report"""
        report = Report(
            stock_symbol="NVDA",
            date=date.today(),
            recommendation="BUY",
            confidence_score=85,
            content={
                "executive_summary": "Strong buy",
                "analysis": "Detailed analysis"
            }
        )
        async_db_session.add(report)
        await async_db_session.commit()
        
        assert report.id is not None
        assert report.stock_symbol == "NVDA"
        assert report.recommendation == "BUY"
        assert report.confidence_score == 85
        assert "executive_summary" in report.content
    
    async def test_report_unique_constraint(self, async_db_session):
        """Test unique constraint on stock_symbol and date"""
        today = date.today()
        report1 = Report(
            stock_symbol="NVDA",
            date=today,
            content={"summary": "Report 1"}
        )
        report2 = Report(
            stock_symbol="NVDA",
            date=today,
            content={"summary": "Report 2"}
        )
        
        async_db_session.add(report1)
        await async_db_session.commit()
        
        async_db_session.add(report2)
        with pytest.raises(IntegrityError):
            await async_db_session.commit()
    
    async def test_report_repr(self):
        """Test report string representation"""
        today = date.today()
        report = Report(
            stock_symbol="AAPL",
            date=today,
            content={}
        )
        assert f"<Report AAPL {today}>" == str(report)


@pytest.mark.asyncio
class TestUserReportModel:
    """Test UserReport model"""
    
    async def test_create_user_report(self, async_db_session, mock_user, mock_report):
        """Test creating a user report"""
        async_db_session.add(mock_user)
        async_db_session.add(mock_report)
        await async_db_session.commit()
        
        user_report = UserReport(
            user_id=mock_user.id,
            report_id=mock_report.id
        )
        async_db_session.add(user_report)
        await async_db_session.commit()
        
        assert user_report.id is not None
        assert user_report.user_id == mock_user.id
        assert user_report.report_id == mock_report.id
        assert user_report.delivered_at is None
        assert user_report.opened_at is None
    
    async def test_user_report_timestamps(self, async_db_session, mock_user, mock_report):
        """Test user report timestamp fields"""
        async_db_session.add(mock_user)
        async_db_session.add(mock_report)
        await async_db_session.commit()
        
        now = datetime.now(timezone.utc)
        user_report = UserReport(
            user_id=mock_user.id,
            report_id=mock_report.id,
            delivered_at=now
        )
        async_db_session.add(user_report)
        await async_db_session.commit()
        
        assert user_report.delivered_at == now
        assert user_report.opened_at is None


@pytest.mark.asyncio
class TestTaskModel:
    """Test Task model"""
    
    async def test_create_task(self, async_db_session):
        """Test creating a task"""
        task = Task(
            type="report_generation",
            status="pending",
            payload={"symbol": "NVDA"}
        )
        async_db_session.add(task)
        await async_db_session.commit()
        
        assert task.id is not None
        assert task.type == "report_generation"
        assert task.status == "pending"
        assert task.payload["symbol"] == "NVDA"
        assert task.attempt_count == 0
        assert task.scheduled_for is not None
    
    async def test_task_status_transitions(self, async_db_session):
        """Test task status transitions"""
        task = Task(
            type="report_generation",
            status="pending",
            payload={}
        )
        async_db_session.add(task)
        await async_db_session.commit()
        
        # Update status to processing
        task.status = "processing"
        task.started_at = datetime.now(timezone.utc)
        await async_db_session.commit()
        
        assert task.status == "processing"
        assert task.started_at is not None
        
        # Update status to completed
        task.status = "completed"
        task.completed_at = datetime.now(timezone.utc)
        task.result = {"success": True}
        await async_db_session.commit()
        
        assert task.status == "completed"
        assert task.completed_at is not None
        assert task.result["success"] is True
    
    async def test_task_retry_mechanism(self, async_db_session):
        """Test task retry mechanism"""
        task = Task(
            type="report_generation",
            status="failed",
            payload={},
            attempt_count=2,
            max_attempts=3,
            error="Temporary failure"
        )
        async_db_session.add(task)
        await async_db_session.commit()
        
        assert task.attempt_count == 2
        assert task.max_attempts == 3
        assert task.error == "Temporary failure"
        
        # Can still retry
        assert task.attempt_count < task.max_attempts
    
    async def test_task_repr(self):
        """Test task string representation"""
        task = Task(
            type="email_notification",
            status="pending",
            payload={}
        )
        assert f"<Task {task.id} email_notification pending>" == str(task)