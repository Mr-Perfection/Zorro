"""
User management service
"""

from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
import structlog

from app.models.user import User, Profile
from app.models.subscription import Subscription
from app.models.report import UserReport

logger = structlog.get_logger()


class UserService:
    """Service for user operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_user_subscription(self, user_id: UUID) -> Optional[Subscription]:
        """Get user's active subscription"""
        result = await self.db.execute(
            select(Subscription).where(
                Subscription.user_id == user_id
            ).order_by(Subscription.created_at.desc())
        )
        return result.scalar_one_or_none()
    
    async def create_subscription(
        self,
        user_id: UUID,
        stock_symbol: str
    ) -> Subscription:
        """Create new subscription"""
        subscription = Subscription(
            user_id=user_id,
            stock_symbol=stock_symbol.upper(),
            is_paused=False,
            email_enabled=True
        )
        self.db.add(subscription)
        await self.db.commit()
        return subscription
    
    async def update_stock_symbol(
        self,
        subscription_id: UUID,
        new_symbol: str
    ) -> None:
        """Update subscription stock symbol"""
        result = await self.db.execute(
            select(Subscription).where(Subscription.id == subscription_id)
        )
        subscription = result.scalar_one_or_none()
        
        if subscription:
            subscription.stock_symbol = new_symbol.upper()
            subscription.updated_at = datetime.utcnow()
            await self.db.commit()
    
    async def update_persona(self, user_id: UUID, persona_type: str) -> None:
        """Update user's persona type"""
        # Get or create profile
        result = await self.db.execute(
            select(Profile).where(Profile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()
        
        if profile:
            profile.persona_type = persona_type
            profile.updated_at = datetime.utcnow()
        else:
            profile = Profile(
                user_id=user_id,
                persona_type=persona_type
            )
            self.db.add(profile)
        
        await self.db.commit()
    
    async def get_email_status(self, user_id: UUID) -> Dict[str, Any]:
        """Get email delivery status for user"""
        # Get subscription
        subscription = await self.get_user_subscription(user_id)
        
        if not subscription:
            return {
                "email_enabled": False,
                "last_sent": None,
                "last_opened": None,
                "delivery_time": "08:00 EST",
                "frequency": "weekdays",
                "total_sent": 0,
                "total_opened": 0
            }
        
        # Count emails sent and opened
        sent_result = await self.db.execute(
            select(func.count()).select_from(UserReport).where(
                and_(
                    UserReport.user_id == user_id,
                    UserReport.delivered_at.is_not(None)
                )
            )
        )
        total_sent = sent_result.scalar() or 0
        
        opened_result = await self.db.execute(
            select(func.count()).select_from(UserReport).where(
                and_(
                    UserReport.user_id == user_id,
                    UserReport.opened_at.is_not(None)
                )
            )
        )
        total_opened = opened_result.scalar() or 0
        
        # Get last sent and opened times
        last_report_result = await self.db.execute(
            select(UserReport).where(
                UserReport.user_id == user_id
            ).order_by(UserReport.delivered_at.desc()).limit(1)
        )
        last_report = last_report_result.scalar_one_or_none()
        
        return {
            "email_enabled": subscription.email_enabled,
            "last_sent": last_report.delivered_at if last_report else None,
            "last_opened": last_report.opened_at if last_report else None,
            "delivery_time": "08:00 EST",
            "frequency": "weekdays",
            "total_sent": total_sent,
            "total_opened": total_opened
        }