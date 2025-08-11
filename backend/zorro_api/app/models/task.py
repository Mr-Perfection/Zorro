"""
Task queue model
"""

from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Integer,
    DateTime,
    Text,
    Boolean,
    Index,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.database import Base


class Task(Base):
    """
    Task queue model - PostgreSQL acts as both queue and result storage
    """
    __tablename__ = "tasks"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    
    # Task metadata
    type = Column(String(50), nullable=False)  # report_generation
    status = Column(String(20), nullable=False, default="pending")  # pending, processing, completed, failed, cancelled
    
    # Task data
    payload = Column(JSONB, nullable=False)  # Input data
    result = Column(JSONB, nullable=True)  # Output data
    error = Column(Text, nullable=True)  # Error message if failed
    
    # Retry logic
    attempts = Column(Integer, default=0)
    max_attempts = Column(Integer, default=3)
    
    # Provider tracking
    provider_used = Column(String(20), nullable=True)  # openai, anthropic
    
    # Worker locking (for PostgreSQL queue pattern)
    locked_at = Column(DateTime(timezone=True), nullable=True)
    locked_by = Column(String(100), nullable=True)
    
    # Timestamps
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), nullable=False)
    
    # Indexes for efficient queue operations
    __table_args__ = (
        # Index for pending tasks (queue queries)
        Index(
            "idx_pending_tasks",
            "status",
            "created_at",
            postgresql_where=(status == "pending"),
        ),
        # Index for cleanup queries
        Index(
            "idx_task_cleanup",
            "status",
            "completed_at",
        ),
        # Index for stuck task detection
        Index(
            "idx_stuck_tasks",
            "status",
            "locked_at",
            postgresql_where=(status == "processing"),
        ),
    )
    
    def __repr__(self):
        return f"<Task {self.id} {self.type} {self.status}>"