"""
Stock validation and information endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.database import get_db
from app.schemas.stock import (
    StockValidateRequest,
    StockValidateResponse,
    PopularStocksResponse,
)
from app.services.stock_service import StockService
from app.services.auth_service import get_current_user
from app.models.user import User

router = APIRouter()
logger = structlog.get_logger()


@router.post("/validate", response_model=StockValidateResponse)
async def validate_stock_symbol(
    request: StockValidateRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Check if a stock symbol is valid and tradeable.
    """
    service = StockService()
    
    try:
        stock_info = await service.get_stock_info(request.symbol)
        
        if stock_info:
            return StockValidateResponse(
                valid=True,
                symbol=stock_info["symbol"],
                company_name=stock_info["company_name"],
                exchange=stock_info.get("exchange"),
                market_cap=stock_info.get("market_cap"),
                sector=stock_info.get("sector"),
            )
        else:
            return StockValidateResponse(
                valid=False,
                symbol=request.symbol.upper(),
                error="Symbol not found",
            )
    except Exception as e:
        logger.error(
            "Stock validation error",
            symbol=request.symbol,
            error=str(e),
        )
        return StockValidateResponse(
            valid=False,
            symbol=request.symbol.upper(),
            error="Validation service unavailable",
        )


@router.get("/popular", response_model=PopularStocksResponse)
async def get_popular_stocks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get a list of popular stocks for quick selection.
    """
    service = StockService()
    
    # Get popular stocks from database (based on subscriber count)
    popular = await service.get_popular_stocks(db)
    
    # If no data, return default popular stocks
    if not popular:
        popular = [
            {
                "symbol": "NVDA",
                "company_name": "NVIDIA Corporation",
                "popularity_rank": 1,
                "subscriber_count": 0,
            },
            {
                "symbol": "AAPL",
                "company_name": "Apple Inc.",
                "popularity_rank": 2,
                "subscriber_count": 0,
            },
            {
                "symbol": "TSLA",
                "company_name": "Tesla, Inc.",
                "popularity_rank": 3,
                "subscriber_count": 0,
            },
            {
                "symbol": "MSFT",
                "company_name": "Microsoft Corporation",
                "popularity_rank": 4,
                "subscriber_count": 0,
            },
            {
                "symbol": "GOOGL",
                "company_name": "Alphabet Inc.",
                "popularity_rank": 5,
                "subscriber_count": 0,
            },
        ]
    
    return PopularStocksResponse(stocks=popular)