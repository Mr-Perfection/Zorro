"""
Database connection and session management
"""

from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool
from sqlalchemy import text
from contextlib import asynccontextmanager
import structlog

from app.config import settings

logger = structlog.get_logger()

# Create async engine
if settings.is_development or settings.environment == "testing":
    # Use NullPool for development and testing (no connection pooling)
    engine = create_async_engine(
        settings.database_url_async,
        echo=settings.debug,
        poolclass=NullPool,
    )
else:
    # Use connection pooling for production
    engine = create_async_engine(
        settings.database_url_async,
        echo=settings.debug,
        pool_size=10 if settings.is_production else 5,
        max_overflow=20 if settings.is_production else 10,
    )

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base class for models
Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to get database session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def get_db_context():
    """
    Context manager for database session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


class DatabaseService:
    """Service for database operations"""
    
    def __init__(self):
        self.engine = engine
        self.session_factory = AsyncSessionLocal
    
    async def create_tables(self):
        """Create all tables"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    
    async def drop_tables(self):
        """Drop all tables (use with caution!)"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
    
    async def health_check(self) -> bool:
        """Check database connectivity"""
        try:
            async with self.session_factory() as session:
                await session.execute(text("SELECT 1"))
                return True
        except Exception as e:
            logger.error("Database health check failed", error=str(e))
            return False
    
    async def execute_raw(self, query: str, params: Optional[dict] = None):
        """Execute raw SQL query"""
        async with self.session_factory() as session:
            result = await session.execute(query, params or {})
            await session.commit()
            return result


# Global database service instance
db_service = DatabaseService()