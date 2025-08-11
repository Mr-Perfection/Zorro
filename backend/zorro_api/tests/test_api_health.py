"""
Tests for health check API endpoints
"""

import pytest
from unittest.mock import patch, AsyncMock


@pytest.mark.asyncio
class TestHealthAPI:
    """Test health check API endpoints"""
    
    async def test_health_check_all_healthy(self, async_client):
        """Test GET /api/v1/health with all services healthy"""
        with patch("app.api.v1.health.check_database_health", new_callable=AsyncMock, return_value=True):
            with patch("app.api.v1.health.check_openai_health", new_callable=AsyncMock, return_value=True):
                with patch("app.api.v1.health.check_anthropic_health", new_callable=AsyncMock, return_value=True):
                    response = await async_client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["database"] is True
        assert data["openai"] is True
        assert data["anthropic"] is True
        assert "timestamp" in data
    
    async def test_health_check_database_unhealthy(self, async_client):
        """Test GET /api/v1/health with database unhealthy"""
        with patch("app.api.v1.health.check_database_health", new_callable=AsyncMock, return_value=False):
            with patch("app.api.v1.health.check_openai_health", new_callable=AsyncMock, return_value=True):
                with patch("app.api.v1.health.check_anthropic_health", new_callable=AsyncMock, return_value=True):
                    response = await async_client.get("/api/v1/health")
        
        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "unhealthy"
        assert data["database"] is False
        assert data["openai"] is True
        assert data["anthropic"] is True
    
    async def test_health_check_openai_unhealthy(self, async_client):
        """Test GET /api/v1/health with OpenAI unhealthy"""
        with patch("app.api.v1.health.check_database_health", new_callable=AsyncMock, return_value=True):
            with patch("app.api.v1.health.check_openai_health", new_callable=AsyncMock, return_value=False):
                with patch("app.api.v1.health.check_anthropic_health", new_callable=AsyncMock, return_value=True):
                    response = await async_client.get("/api/v1/health")
        
        # OpenAI being down is not critical if Anthropic is up
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "degraded"
        assert data["database"] is True
        assert data["openai"] is False
        assert data["anthropic"] is True
    
    async def test_health_check_both_llm_unhealthy(self, async_client):
        """Test GET /api/v1/health with both LLMs unhealthy"""
        with patch("app.api.v1.health.check_database_health", new_callable=AsyncMock, return_value=True):
            with patch("app.api.v1.health.check_openai_health", new_callable=AsyncMock, return_value=False):
                with patch("app.api.v1.health.check_anthropic_health", new_callable=AsyncMock, return_value=False):
                    response = await async_client.get("/api/v1/health")
        
        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "unhealthy"
        assert data["database"] is True
        assert data["openai"] is False
        assert data["anthropic"] is False
    
    async def test_health_check_with_exception(self, async_client):
        """Test GET /api/v1/health with exception during check"""
        with patch("app.api.v1.health.check_database_health", 
                  new_callable=AsyncMock, 
                  side_effect=Exception("Database connection failed")):
            response = await async_client.get("/api/v1/health")
        
        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "unhealthy"
        assert data["database"] is False
    
    async def test_liveness_check(self, async_client):
        """Test GET /api/v1/health/live"""
        response = await async_client.get("/api/v1/health/live")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "alive"
        assert "timestamp" in data
    
    async def test_readiness_check_ready(self, async_client):
        """Test GET /api/v1/health/ready when ready"""
        with patch("app.api.v1.health.check_database_health", new_callable=AsyncMock, return_value=True):
            response = await async_client.get("/api/v1/health/ready")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ready"
        assert data["database"] is True
    
    async def test_readiness_check_not_ready(self, async_client):
        """Test GET /api/v1/health/ready when not ready"""
        with patch("app.api.v1.health.check_database_health", new_callable=AsyncMock, return_value=False):
            response = await async_client.get("/api/v1/health/ready")
        
        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "not_ready"
        assert data["database"] is False