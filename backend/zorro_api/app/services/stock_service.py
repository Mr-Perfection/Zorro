"""
Stock validation and information service
"""

from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import yfinance as yf
import structlog

from app.models.subscription import Subscription
from app.config import settings

logger = structlog.get_logger()


class StockService:
    """Service for stock operations"""
    
    async def validate_symbol(self, symbol: str) -> bool:
        """Validate if a stock symbol exists"""
        if not settings.yahoo_finance_enabled:
            # Mock validation for testing
            valid_symbols = ["AAPL", "GOOGL", "MSFT", "NVDA", "TSLA", "META", "AMZN"]
            return symbol.upper() in valid_symbols
        
        try:
            ticker = yf.Ticker(symbol.upper())
            info = ticker.info
            return "symbol" in info and info["symbol"] is not None
        except Exception as e:
            logger.error(f"Error validating symbol {symbol}: {e}")
            return False
    
    async def get_stock_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get detailed stock information"""
        if not settings.yahoo_finance_enabled:
            # Mock data for testing
            mock_data = {
                "NVDA": {
                    "symbol": "NVDA",
                    "company_name": "NVIDIA Corporation",
                    "exchange": "NASDAQ",
                    "market_cap": "1.2T",
                    "sector": "Technology",
                    "current_price": 482.37,
                    "daily_change": 2.65,
                    "volume": "45.2M",
                    "pe_ratio": 65.3,
                    "week_52_high": 502.66,
                    "week_52_low": 204.21,
                }
            }
            return mock_data.get(symbol.upper())
        
        try:
            ticker = yf.Ticker(symbol.upper())
            info = ticker.info
            
            return {
                "symbol": info.get("symbol"),
                "company_name": info.get("longName") or info.get("shortName"),
                "exchange": info.get("exchange"),
                "market_cap": self._format_market_cap(info.get("marketCap")),
                "sector": info.get("sector"),
                "current_price": info.get("currentPrice") or info.get("regularMarketPrice"),
                "daily_change": info.get("regularMarketChangePercent"),
                "volume": self._format_volume(info.get("volume")),
                "pe_ratio": info.get("trailingPE"),
                "week_52_high": info.get("fiftyTwoWeekHigh"),
                "week_52_low": info.get("fiftyTwoWeekLow"),
            }
        except Exception as e:
            logger.error(f"Error getting stock info for {symbol}: {e}")
            return None
    
    async def get_popular_stocks(self, db: AsyncSession) -> List[Dict[str, Any]]:
        """Get popular stocks based on subscriber count"""
        # Query stocks by subscriber count
        result = await db.execute(
            select(
                Subscription.stock_symbol,
                func.count(Subscription.id).label("count")
            )
            .where(Subscription.is_paused == False)
            .group_by(Subscription.stock_symbol)
            .order_by(func.count(Subscription.id).desc())
            .limit(10)
        )
        
        popular = []
        for idx, row in enumerate(result):
            symbol, count = row
            
            # Get company name (mock for MVP)
            company_names = {
                "NVDA": "NVIDIA Corporation",
                "AAPL": "Apple Inc.",
                "TSLA": "Tesla, Inc.",
                "MSFT": "Microsoft Corporation",
                "GOOGL": "Alphabet Inc.",
                "META": "Meta Platforms",
                "AMZN": "Amazon.com Inc.",
            }
            
            popular.append({
                "symbol": symbol,
                "company_name": company_names.get(symbol, f"{symbol} Inc."),
                "popularity_rank": idx + 1,
                "subscriber_count": count,
            })
        
        return popular
    
    def _format_market_cap(self, market_cap: Optional[float]) -> Optional[str]:
        """Format market cap for display"""
        if not market_cap:
            return None
        
        if market_cap >= 1_000_000_000_000:
            return f"{market_cap / 1_000_000_000_000:.1f}T"
        elif market_cap >= 1_000_000_000:
            return f"{market_cap / 1_000_000_000:.1f}B"
        elif market_cap >= 1_000_000:
            return f"{market_cap / 1_000_000:.1f}M"
        else:
            return f"{market_cap:,.0f}"
    
    def _format_volume(self, volume: Optional[float]) -> Optional[str]:
        """Format volume for display"""
        if not volume:
            return None
        
        if volume >= 1_000_000:
            return f"{volume / 1_000_000:.1f}M"
        elif volume >= 1_000:
            return f"{volume / 1_000:.1f}K"
        else:
            return f"{volume:,.0f}"