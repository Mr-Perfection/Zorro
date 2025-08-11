"""
Tests for reports API endpoints
"""

import pytest
from datetime import date, datetime, timedelta, timezone
from unittest.mock import Mock, AsyncMock, patch
from uuid import uuid4

from app.models.report import Report, UserReport


@pytest.mark.asyncio
class TestReportsAPI:
    """Test reports API endpoints"""
    
    async def test_get_reports_list(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/reports"""
        # Create test reports
        reports_data = [
            Report(stock_symbol="NVDA", date=date.today(), recommendation="BUY", 
                  confidence_score=85, content={"summary": "Buy NVDA"}),
            Report(stock_symbol="AAPL", date=date.today(), recommendation="HOLD",
                  confidence_score=70, content={"summary": "Hold AAPL"}),
            Report(stock_symbol="TSLA", date=date.today() - timedelta(days=1),
                  recommendation="SELL", confidence_score=45, content={"summary": "Sell TSLA"})
        ]
        
        for report in reports_data:
            async_db_session.add(report)
        await async_db_session.commit()
        
        # Mock auth
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/reports")
        
        assert response.status_code == 200
        data = response.json()
        assert "reports" in data
        assert len(data["reports"]) == 3
        assert data["total"] == 3
    
    async def test_get_reports_with_filters(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/reports with filters"""
        # Create test reports
        today = date.today()
        yesterday = today - timedelta(days=1)
        
        reports_data = [
            Report(stock_symbol="NVDA", date=today, recommendation="BUY",
                  confidence_score=85, content={}),
            Report(stock_symbol="NVDA", date=yesterday, recommendation="HOLD",
                  confidence_score=70, content={}),
            Report(stock_symbol="AAPL", date=today, recommendation="BUY",
                  confidence_score=80, content={})
        ]
        
        for report in reports_data:
            async_db_session.add(report)
        await async_db_session.commit()
        
        # Test symbol filter
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/reports?symbol=NVDA")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["reports"]) == 2
        assert all(r["stock_symbol"] == "NVDA" for r in data["reports"])
        
        # Test date filter
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.get(f"/api/v1/reports?date={today}")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["reports"]) == 2
        
        # Test combined filters
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.get(f"/api/v1/reports?symbol=NVDA&date={today}")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["reports"]) == 1
    
    async def test_get_reports_pagination(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/reports with pagination"""
        # Create 10 test reports
        for i in range(10):
            report = Report(
                stock_symbol=f"SYM{i}",
                date=date.today() - timedelta(days=i),
                recommendation="BUY",
                confidence_score=80,
                content={}
            )
            async_db_session.add(report)
        await async_db_session.commit()
        
        # Test first page
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/reports?skip=0&limit=5")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["reports"]) == 5
        assert data["total"] == 10
        
        # Test second page
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/reports?skip=5&limit=5")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["reports"]) == 5
    
    async def test_get_report_by_id(self, async_client, async_db_session, mock_user, mock_report):
        """Test GET /api/v1/reports/{report_id}"""
        async_db_session.add(mock_report)
        await async_db_session.commit()
        
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.get(f"/api/v1/reports/{mock_report.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(mock_report.id)
        assert data["stock_symbol"] == mock_report.stock_symbol
        assert data["recommendation"] == mock_report.recommendation
        assert data["confidence_score"] == mock_report.confidence_score
    
    async def test_get_report_not_found(self, async_client, mock_user):
        """Test GET /api/v1/reports/{report_id} with non-existent ID"""
        fake_id = uuid4()
        
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.get(f"/api/v1/reports/{fake_id}")
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Report not found"
    
    async def test_get_user_reports(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/reports/user with user-specific reports"""
        # Create reports
        report1 = Report(stock_symbol="NVDA", date=date.today(), content={})
        report2 = Report(stock_symbol="AAPL", date=date.today(), content={})
        async_db_session.add(report1)
        async_db_session.add(report2)
        await async_db_session.commit()
        
        # Create user reports
        user_report1 = UserReport(user_id=mock_user.id, report_id=report1.id)
        user_report2 = UserReport(user_id=mock_user.id, report_id=report2.id)
        async_db_session.add(user_report1)
        async_db_session.add(user_report2)
        await async_db_session.commit()
        
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/reports/user")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["reports"]) == 2
    
    async def test_mark_report_opened(self, async_client, async_db_session, mock_user, mock_report):
        """Test POST /api/v1/reports/{report_id}/opened"""
        async_db_session.add(mock_user)
        async_db_session.add(mock_report)
        await async_db_session.commit()
        
        # Create user report
        user_report = UserReport(user_id=mock_user.id, report_id=mock_report.id)
        async_db_session.add(user_report)
        await async_db_session.commit()
        
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.post(f"/api/v1/reports/{mock_report.id}/opened")
        
        assert response.status_code == 200
        
        # Verify opened_at was set
        await async_db_session.refresh(user_report)
        assert user_report.opened_at is not None
    
    @patch("app.services.report_service.ReportService.generate_report")
    async def test_trigger_report_generation(self, mock_generate, async_client, mock_user):
        """Test POST /api/v1/reports/generate"""
        mock_generate.return_value = {"task_id": str(uuid4()), "status": "queued"}
        
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.post(
                "/api/v1/reports/generate",
                json={"symbol": "NVDA"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert data["status"] == "queued"
        mock_generate.assert_called_once_with("NVDA")
    
    async def test_trigger_report_generation_invalid_symbol(self, async_client, mock_user):
        """Test POST /api/v1/reports/generate with invalid symbol"""
        with patch("app.api.v1.reports.get_current_user", return_value=mock_user):
            response = await async_client.post(
                "/api/v1/reports/generate",
                json={"symbol": "INVALID123456"}
            )
        
        assert response.status_code == 422
    
    async def test_get_popular_stocks(self, async_client, async_db_session):
        """Test GET /api/v1/reports/popular-stocks"""
        # Create subscriptions for popular stocks
        users = []
        for i in range(3):
            user = Mock(id=uuid4())
            users.append(user)
        
        # NVDA - 3 subscribers
        for user in users:
            async_db_session.add(Mock(
                user_id=user.id,
                stock_symbol="NVDA",
                is_paused=False
            ))
        
        # AAPL - 2 subscribers
        for user in users[:2]:
            async_db_session.add(Mock(
                user_id=user.id,
                stock_symbol="AAPL",
                is_paused=False
            ))
        
        response = await async_client.get("/api/v1/reports/popular-stocks")
        
        assert response.status_code == 200
        data = response.json()
        assert "stocks" in data
        # Note: This would need proper implementation in the actual endpoint
    
    async def test_get_report_unauthorized(self, async_client):
        """Test GET /api/v1/reports without authentication"""
        with patch("app.api.v1.reports.get_current_user", side_effect=Exception("Unauthorized")):
            response = await async_client.get("/api/v1/reports")
        
        assert response.status_code == 401 or response.status_code == 403