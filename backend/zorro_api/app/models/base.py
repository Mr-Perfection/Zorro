"""
Base model with SQLite compatibility
"""

from sqlalchemy import JSON
from sqlalchemy.dialects.postgresql import JSONB as PostgreSQL_JSONB
from app.config import settings


def get_json_field():
    """Return appropriate JSON field type based on database"""
    if settings.environment == "testing" or "sqlite" in settings.database_url_async:
        return JSON
    return PostgreSQL_JSONB