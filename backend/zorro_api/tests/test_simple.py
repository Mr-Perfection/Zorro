"""
Simplest possible test to verify basic setup
"""

import os

# Set environment variables before any imports
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["ENVIRONMENT"] = "testing"
os.environ["OPENAI_API_KEY"] = "test-openai-key"
os.environ["ANTHROPIC_API_KEY"] = "test-anthropic-key"
os.environ["JWT_SECRET_KEY"] = "test-jwt-secret-key-for-testing-only"
os.environ["CRON_API_KEY"] = "test-cron-api-key"
os.environ["CORS_ORIGINS"] = '["http://localhost:3000"]'
os.environ["SUPABASE_URL"] = "https://test.supabase.co"
os.environ["SUPABASE_KEY"] = "test-supabase-key"


def test_simple():
    """Test that we can import models"""
    from app.models.user import User
    
    user = User(
        email="test@example.com",
        provider="email"
    )
    
    assert user.email == "test@example.com"
    assert user.provider == "email"


def test_report_model():
    """Test that we can create a report model"""
    from app.models.report import Report
    from datetime import date
    
    report = Report(
        stock_symbol="NVDA",
        date=date.today(),
        content={"test": "data"}
    )
    
    assert report.stock_symbol == "NVDA"
    assert report.content == {"test": "data"}