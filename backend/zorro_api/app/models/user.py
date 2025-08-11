"""
User and profile models
"""

from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    """
    User model - managed by Supabase Auth
    This is a read-only reference to auth.users
    """
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    email = Column(String, nullable=False, unique=True)
    provider = Column(String, nullable=True)  # google, email
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    profile = relationship("Profile", back_populates="user", uselist=False)
    subscriptions = relationship("Subscription", back_populates="user")
    reports = relationship("Report", back_populates="user")
    
    def __repr__(self):
        return f"<User {self.email}>"


class Profile(Base):
    """
    User profile for additional metadata
    """
    __tablename__ = "profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True)
    persona_type = Column(String(50), nullable=True)  # overwhelmed_beginner, cautious_saver, etc.
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="profile")
    
    def __repr__(self):
        return f"<Profile {self.user_id} {self.persona_type}>"