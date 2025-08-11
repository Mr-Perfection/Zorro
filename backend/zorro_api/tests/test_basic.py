"""
Basic tests to verify test setup is working
"""

import pytest
from datetime import datetime, timezone
from uuid import uuid4


def test_basic_assertion():
    """Test that basic assertions work"""
    assert 1 + 1 == 2
    assert True is True


def test_uuid_generation():
    """Test UUID generation"""
    id1 = uuid4()
    id2 = uuid4()
    assert id1 != id2
    assert str(id1) != str(id2)


def test_datetime_creation():
    """Test datetime creation"""
    now = datetime.now(timezone.utc)
    assert now is not None
    assert now.tzinfo is not None


@pytest.mark.asyncio
async def test_async_function():
    """Test that async tests work"""
    async def get_value():
        return 42
    
    result = await get_value()
    assert result == 42


def test_mock_user_fixture(mock_user):
    """Test that mock user fixture works"""
    assert mock_user.email == "test@example.com"
    assert mock_user.provider == "email"
    assert mock_user.id is not None


def test_mock_report_fixture(mock_report):
    """Test that mock report fixture works"""
    assert mock_report.stock_symbol == "NVDA"
    assert mock_report.recommendation == "BUY"
    assert mock_report.confidence_score == 87