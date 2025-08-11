"""
Report schemas
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, Field
from uuid import UUID


class ReportCreate(BaseModel):
    """Request to generate a report"""
    symbol: str = Field(..., min_length=1, max_length=10, description="Stock symbol")


class ReportContent(BaseModel):
    """Report content structure"""
    executive_summary: str
    fundamental_analysis: str
    technical_analysis: str
    sentiment_analysis: str
    risk_assessment: str
    key_factors: List[str]
    entry_points: List[float]
    exit_points: List[float]
    stop_loss: float


class ReportResponse(BaseModel):
    """Report response"""
    id: UUID
    symbol: str
    date: str
    recommendation: str
    confidence_score: int
    content: Dict[str, Any]
    generated_at: datetime
    
    class Config:
        from_attributes = True
        
    @classmethod
    def from_orm(cls, report):
        return cls(
            id=report.id,
            symbol=report.stock_symbol,
            date=report.date.isoformat(),
            recommendation=report.recommendation,
            confidence_score=report.confidence_score,
            content=report.content,
            generated_at=report.generated_at,
        )


class ReportSummary(BaseModel):
    """Report summary for list views"""
    id: UUID
    symbol: str
    date: str
    recommendation: str
    confidence_score: int


class ReportListResponse(BaseModel):
    """List of reports with pagination"""
    reports: List[ReportSummary]
    total: int
    limit: int
    offset: int


class NeededReportsResponse(BaseModel):
    """Response for needed reports endpoint"""
    symbols: List[str]
    count: int
    date: str