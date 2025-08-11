"""
User subscription model
"""

from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Subscription(Base):
    """
    User subscription for stock tracking
    """
    __tablename__ = "subscriptions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    stock_symbol = Column(String(10), nullable=False)
    is_paused = Column(Boolean, default=False, nullable=False)
    email_enabled = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="subscriptions")
    
    # Indexes
    __table_args__ = (
        # Index for finding unique symbols for report generation
        Index("idx_active_symbols", "stock_symbol", "is_paused"),
        # Index for user lookups
        Index("idx_user_subscriptions", "user_id", "is_paused"),
    )
    
    def __repr__(self):
        return f"<Subscription {self.user_id} {self.stock_symbol}>"