"""
Report generation service
"""

from typing import List, Optional, Tuple
from uuid import UUID
from datetime import date, datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
import structlog

from app.models.report import Report, UserReport
from app.models.task import Task

logger = structlog.get_logger()


class ReportService:
    """Service for report operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_user_report_for_today(self, symbol: str, user_id: UUID) -> Optional[Report]:
        """Get user's report for a symbol today if it exists"""
        result = await self.db.execute(
            select(Report).where(
                and_(
                    Report.user_id == user_id,
                    Report.stock_symbol == symbol.upper(),
                    Report.date == date.today()
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def get_report_by_id(self, report_id: UUID) -> Optional[Report]:
        """Get report by ID"""
        result = await self.db.execute(
            select(Report).where(Report.id == report_id)
        )
        return result.scalar_one_or_none()
    
    async def create_generation_task(self, symbol: str, user_id: UUID) -> Task:
        """Create a task for report generation"""
        task = Task(
            type="report_generation",
            status="pending",
            payload={
                "symbol": symbol.upper(),
                "user_id": str(user_id),
                "requested_at": datetime.utcnow().isoformat()
            }
        )
        self.db.add(task)
        await self.db.commit()
        return task
    
    async def user_has_access(self, user_id: UUID, report: Report) -> bool:
        """Check if user has access to a report"""
        # Users can only access their own reports
        return report.user_id == user_id
    
    async def list_user_reports(
        self,
        user_id: UUID,
        symbol: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        limit: int = 10,
        offset: int = 0
    ) -> Tuple[List[Report], int]:
        """List reports for a user with filters"""
        # Base query - get user's own reports
        query = select(Report).where(Report.user_id == user_id)
        
        # Apply filters
        if symbol:
            query = query.where(Report.stock_symbol == symbol.upper())
        if start_date:
            query = query.where(Report.date >= start_date)
        if end_date:
            query = query.where(Report.date <= end_date)
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.db.scalar(count_query)
        
        # Apply pagination
        query = query.order_by(Report.date.desc()).limit(limit).offset(offset)
        result = await self.db.execute(query)
        reports = result.scalars().all()
        
        return reports, total
    
    async def get_symbols_needing_reports(self) -> List[str]:
        """Get unique symbols that need reports for today"""
        # Get all active subscriptions with unique symbols
        result = await self.db.execute(
            select(Subscription.stock_symbol).where(
                Subscription.is_paused == False
            ).distinct()
        )
        symbols = [row[0] for row in result]
        
        # Filter out symbols that already have reports for today
        existing_result = await self.db.execute(
            select(Report.stock_symbol).where(
                Report.date == date.today()
            )
        )
        existing_symbols = {row[0] for row in existing_result}
        
        # Return symbols that need reports
        return [s for s in symbols if s not in existing_symbols]