"""
Stock schemas
"""

from typing import Optional, List
from pydantic import BaseModel, Field


class StockValidateRequest(BaseModel):
    """Request to validate a stock symbol"""
    symbol: str = Field(..., min_length=1, max_length=10, description="Stock symbol to validate")


class StockValidateResponse(BaseModel):
    """Stock validation response"""
    valid: bool
    symbol: str
    company_name: Optional[str] = None
    exchange: Optional[str] = None
    market_cap: Optional[str] = None
    sector: Optional[str] = None
    error: Optional[str] = None


class PopularStock(BaseModel):
    """Popular stock information"""
    symbol: str
    company_name: str
    popularity_rank: int
    subscriber_count: int


class PopularStocksResponse(BaseModel):
    """List of popular stocks"""
    stocks: List[PopularStock]