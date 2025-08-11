"""
Pytest configuration and fixtures
"""

import asyncio
import pytest
import pytest_asyncio
from typing import AsyncGenerator, Generator
from uuid import uuid4
from datetime import datetime, date, timezone
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool
from httpx import AsyncClient
from unittest.mock import Mock, AsyncMock

# Lazy imports to avoid circular dependencies
import os

# Set all required environment variables for testing
os.environ["DATABASE_URL"] = "postgresql://postgres@localhost/zorro_test"
os.environ["DATABASE_URL_ASYNC"] = "postgresql+asyncpg://postgres@localhost/zorro_test"
os.environ["ENVIRONMENT"] = "testing"
os.environ["OPENAI_API_KEY"] = "test-openai-key"
os.environ["ANTHROPIC_API_KEY"] = "test-anthropic-key"
os.environ["JWT_SECRET_KEY"] = "test-jwt-secret-key-for-testing-only"
os.environ["CRON_API_KEY"] = "test-cron-api-key"
os.environ["CORS_ORIGINS"] = '["http://localhost:3000"]'
os.environ["SUPABASE_URL"] = "https://test.supabase.co"
os.environ["SUPABASE_KEY"] = "test-supabase-key"


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def async_db_engine():
    """Create async database engine for testing."""
    from app.database import Base
    
    engine = create_async_engine(
        "postgresql+asyncpg://postgres@localhost/zorro_test",
        echo=False,
        poolclass=NullPool,
    )
    
    async with engine.begin() as conn:
        # Drop all tables first to ensure clean state
        await conn.run_sync(Base.metadata.drop_all)
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Clean up after tests
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest_asyncio.fixture
async def async_db_session(async_db_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create async database session for testing."""
    async_session = async_sessionmaker(
        async_db_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    async with async_session() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create async HTTP client for testing."""
    from app.main import app
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def mock_user():
    """Create a mock user."""
    from app.models.user import User
    
    user = User(
        id=uuid4(),
        email="test@example.com",
        provider="email",
        created_at=datetime.now(timezone.utc)
    )
    return user


@pytest.fixture
def mock_profile(mock_user):
    """Create a mock profile."""
    from app.models.user import Profile
    
    profile = Profile(
        id=uuid4(),
        user_id=mock_user.id,
        persona_type="ambitious_professional",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    return profile


@pytest.fixture
def mock_subscription(mock_user):
    """Create a mock subscription."""
    from app.models.subscription import Subscription
    
    subscription = Subscription(
        id=uuid4(),
        user_id=mock_user.id,
        stock_symbol="NVDA",
        is_paused=False,
        email_enabled=True,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    return subscription


@pytest.fixture
def mock_report():
    """Create a mock report."""
    from app.models.report import Report
    
    report = Report(
        id=uuid4(),
        stock_symbol="NVDA",
        date=date.today(),
        recommendation="BUY",
        confidence_score=87,
        content={
            "executive_summary": "Strong buy recommendation",
            "fundamental_analysis": "Excellent fundamentals",
            "technical_analysis": "Bullish trend",
            "sentiment_analysis": "Positive sentiment",
            "risk_assessment": "Low risk",
            "key_factors": ["AI growth", "Strong earnings"],
            "entry_points": [480.0, 475.0],
            "exit_points": [520.0, 515.0],
            "stop_loss": 470.0
        },
        generated_at=datetime.now(timezone.utc)
    )
    return report


@pytest.fixture
def mock_task():
    """Create a mock task."""
    from app.models.task import Task
    
    task = Task(
        id=uuid4(),
        type="report_generation",
        status="pending",
        payload={"symbol": "NVDA"},
        created_at=datetime.now(timezone.utc)
    )
    return task


@pytest.fixture
def mock_jwt_token() -> str:
    """Create a mock JWT token."""
    return "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3OC05MGFiLWNkZWYtMTIzNC01Njc4OTBhYmNkZWYiLCJlbWFpbCI6InRlc3RAZXhhbXBsZS5jb20iLCJwcm92aWRlciI6ImVtYWlsIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"


@pytest.fixture
def mock_llm_service():
    """Create a mock LLM service."""
    service = Mock()
    service.generate_analysis = AsyncMock(return_value={
        "provider": "openai",
        "recommendation": "BUY",
        "confidence_score": 87,
        "executive_summary": "Strong buy recommendation",
        "fundamental_analysis": "Excellent fundamentals",
        "technical_analysis": "Bullish trend",
        "sentiment_analysis": "Positive sentiment",
        "risk_assessment": "Low risk",
        "key_factors": ["AI growth", "Strong earnings"],
        "entry_points": [480.0, 475.0],
        "exit_points": [520.0, 515.0],
        "stop_loss": 470.0
    })
    service.check_openai_health = AsyncMock(return_value=True)
    service.check_anthropic_health = AsyncMock(return_value=True)
    return service


@pytest.fixture
def mock_stock_service():
    """Create a mock stock service."""
    service = Mock()
    service.validate_symbol = AsyncMock(return_value=True)
    service.get_stock_info = AsyncMock(return_value={
        "symbol": "NVDA",
        "company_name": "NVIDIA Corporation",
        "exchange": "NASDAQ",
        "market_cap": "1.2T",
        "sector": "Technology",
        "current_price": 482.37,
        "daily_change": 2.65,
        "volume": "45.2M",
        "pe_ratio": 65.3,
        "week_52_high": 502.66,
        "week_52_low": 204.21,
    })
    service.get_popular_stocks = AsyncMock(return_value=[
        {
            "symbol": "NVDA",
            "company_name": "NVIDIA Corporation",
            "popularity_rank": 1,
            "subscriber_count": 450
        },
        {
            "symbol": "AAPL",
            "company_name": "Apple Inc.",
            "popularity_rank": 2,
            "subscriber_count": 380
        }
    ])
    return service