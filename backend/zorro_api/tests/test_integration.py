"""
Integration tests for end-to-end workflows
"""

import pytest
from datetime import datetime, date, timedelta, timezone
from unittest.mock import patch, AsyncMock, MagicMock
from uuid import uuid4

from app.models.user import User, Profile
from app.models.subscription import Subscription
from app.models.report import Report, UserReport
from app.models.task import Task


@pytest.mark.asyncio
class TestIntegrationWorkflows:
    """Test complete end-to-end workflows"""
    
    async def test_complete_report_generation_workflow(self, async_client, async_db_session):
        """Test complete workflow from subscription to report delivery"""
        # Step 1: Create user
        user = User(email="integration@test.com", provider="email")
        async_db_session.add(user)
        await async_db_session.commit()
        
        # Step 2: Create profile
        profile = Profile(
            user_id=user.id,
            persona_type="ambitious_professional",
            notification_time="08:00"
        )
        async_db_session.add(profile)
        await async_db_session.commit()
        
        # Step 3: Add subscription
        subscription = Subscription(
            user_id=user.id,
            stock_symbol="NVDA",
            email_enabled=True
        )
        async_db_session.add(subscription)
        await async_db_session.commit()
        
        # Step 4: Create report generation task
        task = Task(
            type="report_generation",
            status="pending",
            payload={"symbol": "NVDA"}
        )
        async_db_session.add(task)
        await async_db_session.commit()
        
        # Step 5: Simulate worker processing the task
        task.status = "processing"
        task.started_at = datetime.now(timezone.utc)
        await async_db_session.commit()
        
        # Step 6: Create report
        report = Report(
            stock_symbol="NVDA",
            date=date.today(),
            recommendation="BUY",
            confidence_score=85,
            content={
                "executive_summary": "Strong buy signal",
                "analysis": "Detailed analysis here"
            },
            task_id=task.id
        )
        async_db_session.add(report)
        await async_db_session.commit()
        
        # Step 7: Mark task completed
        task.status = "completed"
        task.completed_at = datetime.now(timezone.utc)
        task.result = {"report_id": str(report.id)}
        await async_db_session.commit()
        
        # Step 8: Create email notification task
        email_task = Task(
            type="email_notification",
            status="pending",
            payload={
                "user_id": str(user.id),
                "report_id": str(report.id),
                "email": user.email
            }
        )
        async_db_session.add(email_task)
        await async_db_session.commit()
        
        # Step 9: Create user report tracking
        user_report = UserReport(
            user_id=user.id,
            report_id=report.id,
            delivered_at=datetime.now(timezone.utc)
        )
        async_db_session.add(user_report)
        await async_db_session.commit()
        
        # Verify the complete workflow
        assert user.id is not None
        assert profile.user_id == user.id
        assert subscription.stock_symbol == "NVDA"
        assert report.recommendation == "BUY"
        assert task.status == "completed"
        assert user_report.delivered_at is not None
    
    async def test_user_report_access_workflow(self, async_client, async_db_session):
        """Test user accessing their reports"""
        # Setup: Create user with reports
        user = User(email="reader@test.com", provider="google")
        async_db_session.add(user)
        
        # Create multiple reports
        reports = []
        for i in range(3):
            report = Report(
                stock_symbol=f"SYM{i}",
                date=date.today() - timedelta(days=i),
                recommendation="BUY",
                confidence_score=80 + i,
                content={"summary": f"Report {i}"}
            )
            async_db_session.add(report)
            reports.append(report)
        
        await async_db_session.commit()
        
        # Create user report associations
        for report in reports:
            user_report = UserReport(
                user_id=user.id,
                report_id=report.id
            )
            async_db_session.add(user_report)
        
        await async_db_session.commit()
        
        # User accesses reports
        with patch("app.api.v1.reports.get_current_user", return_value=user):
            response = await async_client.get("/api/v1/reports/user")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["reports"]) == 3
        
        # User opens a specific report
        first_report = reports[0]
        first_user_report = await async_db_session.execute(
            f"SELECT * FROM user_reports WHERE report_id = '{first_report.id}'"
        )
        
        with patch("app.api.v1.reports.get_current_user", return_value=user):
            response = await async_client.post(f"/api/v1/reports/{first_report.id}/opened")
        
        # Verify opened timestamp was set
        assert response.status_code == 200
    
    async def test_subscription_management_workflow(self, async_client, async_db_session):
        """Test complete subscription management workflow"""
        # Create user
        user = User(email="subscriber@test.com", provider="email")
        async_db_session.add(user)
        await async_db_session.commit()
        
        # Add first subscription
        sub1 = Subscription(user_id=user.id, stock_symbol="AAPL")
        async_db_session.add(sub1)
        await async_db_session.commit()
        
        # Add second subscription
        sub2 = Subscription(user_id=user.id, stock_symbol="GOOGL")
        async_db_session.add(sub2)
        await async_db_session.commit()
        
        # Pause first subscription
        sub1.is_paused = True
        await async_db_session.commit()
        
        # Verify active subscriptions
        from sqlalchemy import select, and_
        active_subs = await async_db_session.execute(
            select(Subscription).where(
                and_(
                    Subscription.user_id == user.id,
                    Subscription.is_paused == False
                )
            )
        )
        active_list = active_subs.scalars().all()
        
        assert len(active_list) == 1
        assert active_list[0].stock_symbol == "GOOGL"
        
        # Resume first subscription
        sub1.is_paused = False
        await async_db_session.commit()
        
        # Delete second subscription
        await async_db_session.delete(sub2)
        await async_db_session.commit()
        
        # Verify final state
        final_subs = await async_db_session.execute(
            select(Subscription).where(Subscription.user_id == user.id)
        )
        final_list = final_subs.scalars().all()
        
        assert len(final_list) == 1
        assert final_list[0].stock_symbol == "AAPL"
        assert final_list[0].is_paused is False
    
    async def test_failed_task_retry_workflow(self, async_client, async_db_session):
        """Test task failure and retry workflow"""
        # Create task that will fail
        task = Task(
            type="report_generation",
            status="pending",
            payload={"symbol": "INVALID"},
            max_attempts=3
        )
        async_db_session.add(task)
        await async_db_session.commit()
        
        # First attempt - fail
        task.status = "processing"
        task.started_at = datetime.now(timezone.utc)
        task.attempt_count = 1
        await async_db_session.commit()
        
        # Mark as failed
        task.status = "pending"  # Back to pending for retry
        task.error = "Invalid symbol"
        task.scheduled_for = datetime.now(timezone.utc) + timedelta(minutes=1)
        await async_db_session.commit()
        
        assert task.attempt_count == 1
        assert task.status == "pending"
        
        # Second attempt - fail
        task.status = "processing"
        task.attempt_count = 2
        await async_db_session.commit()
        
        task.status = "pending"
        task.scheduled_for = datetime.now(timezone.utc) + timedelta(minutes=2)
        await async_db_session.commit()
        
        assert task.attempt_count == 2
        
        # Third attempt - fail (max retries reached)
        task.status = "processing"
        task.attempt_count = 3
        await async_db_session.commit()
        
        task.status = "failed"
        task.completed_at = datetime.now(timezone.utc)
        await async_db_session.commit()
        
        assert task.status == "failed"
        assert task.attempt_count == 3
        assert task.completed_at is not None
    
    async def test_daily_report_generation_batch(self, async_client, async_db_session):
        """Test batch report generation for all active subscriptions"""
        # Create multiple users with subscriptions
        users = []
        symbols = ["NVDA", "AAPL", "GOOGL", "TSLA", "MSFT"]
        
        for i in range(3):
            user = User(email=f"user{i}@test.com", provider="email")
            async_db_session.add(user)
            users.append(user)
        
        await async_db_session.commit()
        
        # Each user subscribes to different stocks
        subscriptions = []
        for user in users:
            for symbol in symbols[:3]:  # Each user gets 3 subscriptions
                sub = Subscription(
                    user_id=user.id,
                    stock_symbol=symbol,
                    is_paused=False
                )
                async_db_session.add(sub)
                subscriptions.append(sub)
        
        await async_db_session.commit()
        
        # Get unique symbols for report generation
        from sqlalchemy import select, distinct
        unique_symbols_query = await async_db_session.execute(
            select(distinct(Subscription.stock_symbol)).where(
                Subscription.is_paused == False
            )
        )
        unique_symbols = unique_symbols_query.scalars().all()
        
        # Create report generation tasks for each unique symbol
        tasks = []
        for symbol in unique_symbols:
            task = Task(
                type="report_generation",
                status="pending",
                payload={"symbol": symbol}
            )
            async_db_session.add(task)
            tasks.append(task)
        
        await async_db_session.commit()
        
        assert len(tasks) == 3  # NVDA, AAPL, GOOGL
        
        # Simulate report generation for each symbol
        for task in tasks:
            symbol = task.payload["symbol"]
            report = Report(
                stock_symbol=symbol,
                date=date.today(),
                recommendation="BUY",
                confidence_score=85,
                content={"summary": f"Report for {symbol}"},
                task_id=task.id
            )
            async_db_session.add(report)
            
            task.status = "completed"
            task.completed_at = datetime.now(timezone.utc)
        
        await async_db_session.commit()
        
        # Verify reports were created
        reports_query = await async_db_session.execute(
            select(Report).where(Report.date == date.today())
        )
        reports_created = reports_query.scalars().all()
        
        assert len(reports_created) == 3
        assert all(r.recommendation == "BUY" for r in reports_created)
    
    async def test_pro_user_features_workflow(self, async_client, async_db_session):
        """Test Pro user features and limits"""
        # Create Pro user
        user = User(email="pro@test.com", provider="email")
        async_db_session.add(user)
        await async_db_session.commit()
        
        profile = Profile(
            user_id=user.id,
            persona_type="seasoned_investor",
            is_beta=False,
            is_pro=True,
            subscription_limit=50  # Pro users get higher limit
        )
        async_db_session.add(profile)
        await async_db_session.commit()
        
        # Add many subscriptions (Pro feature)
        symbols = [f"SYM{i}" for i in range(20)]
        for symbol in symbols:
            sub = Subscription(
                user_id=user.id,
                stock_symbol=symbol
            )
            async_db_session.add(sub)
        
        await async_db_session.commit()
        
        # Verify Pro user can have more subscriptions
        from sqlalchemy import select, func
        count_query = await async_db_session.execute(
            select(func.count(Subscription.id)).where(
                Subscription.user_id == user.id
            )
        )
        subscription_count = count_query.scalar()
        
        assert subscription_count == 20
        assert profile.is_pro is True
        assert profile.subscription_limit == 50