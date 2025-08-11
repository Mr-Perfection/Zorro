"""
Report models
"""

from uuid import uuid4
from datetime import datetime, date, timezone
from sqlalchemy import (
    Column,
    String,
    Integer,
    Date,
    DateTime,
    ForeignKey,
    Index,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Report(Base):
    """
    User-owned report model - each user can have their own reports
    """
    __tablename__ = "reports"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)  # Owner of the report
    stock_symbol = Column(String(10), nullable=False)
    date = Column(Date, nullable=False, default=date.today)
    recommendation = Column(String(10), nullable=True)  # BUY, HOLD, SELL
    confidence_score = Column(Integer, nullable=True)  # 0-100
    content_url = Column(String(500), nullable=True)  # S3 URL for full report content
    provider_used = Column(String(50), nullable=True)  # Which LLM provider was used
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id"), nullable=True)
    generated_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="reports")
    user_reports = relationship("UserReport", back_populates="report")
    
    # Indexes for efficient queries
    __table_args__ = (
        # Index for user's reports
        Index("idx_user_reports", "user_id", "date", "stock_symbol"),
        # Index for report lookups
        Index("idx_report_lookup", "stock_symbol", "date"),
    )
    
    def __repr__(self):
        return f"<Report {self.stock_symbol} {self.date}>"


class UserReport(Base):
    """
    Tracks which users have received which reports
    """
    __tablename__ = "user_reports"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    report_id = Column(UUID(as_uuid=True), ForeignKey("reports.id"), nullable=False)
    delivered_at = Column(DateTime(timezone=True), nullable=True)  # When email was sent
    opened_at = Column(DateTime(timezone=True), nullable=True)  # When user viewed report
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    report = relationship("Report", back_populates="user_reports")
    
    # Indexes
    __table_args__ = (
        # Index for user report history
        Index("idx_user_report_history", "user_id", "created_at"),
        # Index for delivery tracking
        Index("idx_delivery_tracking", "delivered_at", "user_id"),
    )
    
    def __repr__(self):
        return f"<UserReport {self.user_id} {self.report_id}>"