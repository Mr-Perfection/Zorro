"""
Tests for users API endpoints
"""

import pytest
from unittest.mock import patch, AsyncMock
from uuid import uuid4
from datetime import datetime, timezone

from app.models.user import User, Profile
from app.models.subscription import Subscription


@pytest.mark.asyncio
class TestUsersAPI:
    """Test users API endpoints"""
    
    async def test_get_current_user(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/users/me"""
        async_db_session.add(mock_user)
        await async_db_session.commit()
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/users/me")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(mock_user.id)
        assert data["email"] == mock_user.email
        assert data["provider"] == mock_user.provider
    
    async def test_get_user_profile(self, async_client, async_db_session, mock_user, mock_profile):
        """Test GET /api/v1/users/profile"""
        async_db_session.add(mock_user)
        async_db_session.add(mock_profile)
        await async_db_session.commit()
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/users/profile")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(mock_profile.id)
        assert data["persona_type"] == mock_profile.persona_type
        assert data["is_beta"] is True
    
    async def test_get_profile_not_found(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/users/profile when profile doesn't exist"""
        async_db_session.add(mock_user)
        await async_db_session.commit()
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/users/profile")
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Profile not found"
    
    async def test_create_profile(self, async_client, async_db_session, mock_user):
        """Test POST /api/v1/users/profile"""
        async_db_session.add(mock_user)
        await async_db_session.commit()
        
        profile_data = {
            "persona_type": "ambitious_professional",
            "communication_style": "detailed",
            "experience_level": "advanced",
            "interests": ["AI", "Technology"],
            "notification_time": "08:00"
        }
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.post("/api/v1/users/profile", json=profile_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["persona_type"] == "ambitious_professional"
        assert data["communication_style"] == "detailed"
        assert data["experience_level"] == "advanced"
        assert "AI" in data["interests"]
    
    async def test_update_profile(self, async_client, async_db_session, mock_user, mock_profile):
        """Test PUT /api/v1/users/profile"""
        async_db_session.add(mock_user)
        async_db_session.add(mock_profile)
        await async_db_session.commit()
        
        update_data = {
            "communication_style": "conversational",
            "notification_time": "17:00"
        }
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.put("/api/v1/users/profile", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["communication_style"] == "conversational"
        assert data["notification_time"] == "17:00"
    
    async def test_get_user_subscriptions(self, async_client, async_db_session, mock_user):
        """Test GET /api/v1/users/subscriptions"""
        async_db_session.add(mock_user)
        
        # Create subscriptions
        subscriptions = [
            Subscription(user_id=mock_user.id, stock_symbol="NVDA"),
            Subscription(user_id=mock_user.id, stock_symbol="AAPL"),
            Subscription(user_id=mock_user.id, stock_symbol="TSLA", is_paused=True)
        ]
        
        for sub in subscriptions:
            async_db_session.add(sub)
        await async_db_session.commit()
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.get("/api/v1/users/subscriptions")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["subscriptions"]) == 3
        assert any(s["stock_symbol"] == "NVDA" for s in data["subscriptions"])
        assert any(s["is_paused"] is True for s in data["subscriptions"])
    
    async def test_add_subscription(self, async_client, async_db_session, mock_user):
        """Test POST /api/v1/users/subscriptions"""
        async_db_session.add(mock_user)
        await async_db_session.commit()
        
        subscription_data = {
            "stock_symbol": "GOOGL",
            "email_enabled": True
        }
        
        # Mock stock validation
        with patch("app.services.stock_service.StockService.validate_symbol", 
                  new_callable=AsyncMock, return_value=True):
            with patch("app.api.v1.users.get_current_user", return_value=mock_user):
                response = await async_client.post("/api/v1/users/subscriptions", 
                                                  json=subscription_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["stock_symbol"] == "GOOGL"
        assert data["email_enabled"] is True
        assert data["is_paused"] is False
    
    async def test_add_duplicate_subscription(self, async_client, async_db_session, mock_user):
        """Test POST /api/v1/users/subscriptions with duplicate symbol"""
        async_db_session.add(mock_user)
        
        # Create existing subscription
        existing_sub = Subscription(user_id=mock_user.id, stock_symbol="NVDA")
        async_db_session.add(existing_sub)
        await async_db_session.commit()
        
        subscription_data = {
            "stock_symbol": "NVDA",
            "email_enabled": True
        }
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.post("/api/v1/users/subscriptions", 
                                              json=subscription_data)
        
        assert response.status_code == 400
        assert "Already subscribed" in response.json()["detail"]
    
    async def test_update_subscription(self, async_client, async_db_session, mock_user, mock_subscription):
        """Test PUT /api/v1/users/subscriptions/{subscription_id}"""
        async_db_session.add(mock_user)
        async_db_session.add(mock_subscription)
        await async_db_session.commit()
        
        update_data = {
            "is_paused": True,
            "email_enabled": False
        }
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.put(
                f"/api/v1/users/subscriptions/{mock_subscription.id}",
                json=update_data
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_paused"] is True
        assert data["email_enabled"] is False
    
    async def test_delete_subscription(self, async_client, async_db_session, mock_user, mock_subscription):
        """Test DELETE /api/v1/users/subscriptions/{subscription_id}"""
        async_db_session.add(mock_user)
        async_db_session.add(mock_subscription)
        await async_db_session.commit()
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.delete(
                f"/api/v1/users/subscriptions/{mock_subscription.id}"
            )
        
        assert response.status_code == 204
        
        # Verify subscription was deleted
        from sqlalchemy import select
        result = await async_db_session.execute(
            select(Subscription).where(Subscription.id == mock_subscription.id)
        )
        assert result.scalar_one_or_none() is None
    
    async def test_subscription_limit(self, async_client, async_db_session, mock_user):
        """Test subscription limit enforcement"""
        async_db_session.add(mock_user)
        
        # Create max subscriptions (assuming limit is 10)
        for i in range(10):
            sub = Subscription(user_id=mock_user.id, stock_symbol=f"SYM{i}")
            async_db_session.add(sub)
        await async_db_session.commit()
        
        subscription_data = {
            "stock_symbol": "NEWSTOCK",
            "email_enabled": True
        }
        
        with patch("app.services.stock_service.StockService.validate_symbol",
                  new_callable=AsyncMock, return_value=True):
            with patch("app.api.v1.users.get_current_user", return_value=mock_user):
                response = await async_client.post("/api/v1/users/subscriptions",
                                                  json=subscription_data)
        
        assert response.status_code == 400
        assert "Subscription limit reached" in response.json()["detail"]
    
    async def test_toggle_beta_access(self, async_client, async_db_session, mock_user, mock_profile):
        """Test POST /api/v1/users/toggle-beta"""
        async_db_session.add(mock_user)
        mock_profile.is_beta = False
        async_db_session.add(mock_profile)
        await async_db_session.commit()
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.post("/api/v1/users/toggle-beta")
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_beta"] is True
        
        # Toggle again
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.post("/api/v1/users/toggle-beta")
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_beta"] is False
    
    async def test_delete_user_account(self, async_client, async_db_session, mock_user):
        """Test DELETE /api/v1/users/account"""
        async_db_session.add(mock_user)
        await async_db_session.commit()
        
        with patch("app.api.v1.users.get_current_user", return_value=mock_user):
            response = await async_client.delete("/api/v1/users/account")
        
        assert response.status_code == 204
        
        # Verify user was soft deleted
        await async_db_session.refresh(mock_user)
        assert mock_user.deleted_at is not None