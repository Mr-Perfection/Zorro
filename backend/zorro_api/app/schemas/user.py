"""
User schemas
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field
from uuid import UUID


class UserSubscriptionResponse(BaseModel):
    """User subscription response"""
    id: UUID
    user_id: UUID
    stock_symbol: str
    is_paused: bool
    email_enabled: bool
    persona_type: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
        
    @classmethod
    def from_orm(cls, subscription):
        # Get persona from profile if available
        persona_type = None
        if hasattr(subscription, 'user') and subscription.user.profile:
            persona_type = subscription.user.profile.persona_type
            
        return cls(
            id=subscription.id,
            user_id=subscription.user_id,
            stock_symbol=subscription.stock_symbol,
            is_paused=subscription.is_paused,
            email_enabled=subscription.email_enabled,
            persona_type=persona_type,
            created_at=subscription.created_at,
            updated_at=subscription.updated_at,
        )


class UpdateStockRequest(BaseModel):
    """Request to update stock symbol"""
    symbol: str = Field(..., min_length=1, max_length=10, description="Stock symbol")


class UpdatePersonaRequest(BaseModel):
    """Request to update persona type"""
    persona_type: str = Field(..., description="Persona type")


class EmailStatusResponse(BaseModel):
    """Email delivery status response"""
    email_enabled: bool
    last_sent: Optional[datetime] = None
    last_opened: Optional[datetime] = None
    delivery_time: str = "08:00 EST"
    frequency: str = "weekdays"
    total_sent: int = 0
    total_opened: int = 0