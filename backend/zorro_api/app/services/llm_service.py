"""
LLM Service with OpenAI → Anthropic fallback
"""

import asyncio
from typing import Dict, Any, Optional
import structlog
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

from app.config import settings
from app.utils.exceptions import ProviderException

logger = structlog.get_logger()


class LLMService:
    """
    Service for LLM operations with simple fallback:
    1. Try OpenAI
    2. If fails, try Anthropic
    """
    
    def __init__(self):
        # Initialize clients
        self.openai_client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.anthropic_client = AsyncAnthropic(api_key=settings.anthropic_api_key)
        
        # Model configurations
        self.openai_model = settings.openai_model
        self.anthropic_model = settings.anthropic_model
        
        # Timeouts
        self.openai_timeout = settings.openai_timeout
        self.anthropic_timeout = settings.anthropic_timeout
    
    async def generate_analysis(
        self,
        symbol: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate stock analysis using LLM with fallback.
        
        Args:
            symbol: Stock symbol
            data: Market data and context
            
        Returns:
            Analysis result with recommendation
        """
        prompt = self._build_analysis_prompt(symbol, data)
        
        # Try OpenAI first
        try:
            logger.info(f"Attempting analysis with OpenAI for {symbol}")
            result = await self._generate_with_openai(prompt)
            return {
                "provider": "openai",
                "symbol": symbol,
                **result
            }
        except Exception as e:
            logger.warning(
                f"OpenAI failed for {symbol}: {str(e)}, trying Anthropic",
                error=str(e),
                symbol=symbol
            )
        
        # Fallback to Anthropic
        try:
            logger.info(f"Attempting analysis with Anthropic for {symbol}")
            result = await self._generate_with_anthropic(prompt)
            return {
                "provider": "anthropic",
                "symbol": symbol,
                **result
            }
        except Exception as e:
            logger.error(
                f"All providers failed for {symbol}",
                error=str(e),
                symbol=symbol
            )
            raise ProviderException(
                provider="All LLM providers",
                message=f"Unable to generate analysis for {symbol}"
            )
    
    async def _generate_with_openai(self, prompt: str) -> Dict[str, Any]:
        """
        Generate analysis using OpenAI.
        """
        try:
            response = await asyncio.wait_for(
                self.openai_client.chat.completions.create(
                    model=self.openai_model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a professional stock analyst providing detailed analysis and recommendations."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.7,
                    max_tokens=2000,
                ),
                timeout=self.openai_timeout
            )
            
            # Parse response
            content = response.choices[0].message.content
            import json
            return json.loads(content)
            
        except asyncio.TimeoutError:
            raise ProviderException("OpenAI", "Request timeout")
        except Exception as e:
            raise ProviderException("OpenAI", str(e))
    
    async def _generate_with_anthropic(self, prompt: str) -> Dict[str, Any]:
        """
        Generate analysis using Anthropic Claude.
        """
        try:
            response = await asyncio.wait_for(
                self.anthropic_client.messages.create(
                    model=self.anthropic_model,
                    max_tokens=2000,
                    temperature=0.7,
                    system="You are a professional stock analyst. Always respond with valid JSON.",
                    messages=[
                        {
                            "role": "user",
                            "content": f"{prompt}\n\nPlease provide your analysis in JSON format."
                        }
                    ]
                ),
                timeout=self.anthropic_timeout
            )
            
            # Parse response
            content = response.content[0].text
            import json
            return json.loads(content)
            
        except asyncio.TimeoutError:
            raise ProviderException("Anthropic", "Request timeout")
        except Exception as e:
            raise ProviderException("Anthropic", str(e))
    
    def _build_analysis_prompt(self, symbol: str, data: Dict[str, Any]) -> str:
        """
        Build the analysis prompt for the LLM.
        """
        return f"""
        Analyze the stock {symbol} based on the following data:
        
        Current Price: ${data.get('current_price', 'N/A')}
        Daily Change: {data.get('daily_change', 'N/A')}%
        Volume: {data.get('volume', 'N/A')}
        Market Cap: {data.get('market_cap', 'N/A')}
        P/E Ratio: {data.get('pe_ratio', 'N/A')}
        52-Week High: ${data.get('week_52_high', 'N/A')}
        52-Week Low: ${data.get('week_52_low', 'N/A')}
        
        Recent News Headlines:
        {data.get('news', 'No recent news available')}
        
        Please provide a comprehensive analysis including:
        1. Executive Summary (30-second overview)
        2. Fundamental Analysis
        3. Technical Analysis
        4. Sentiment Analysis
        5. Risk Assessment
        6. Clear recommendation (BUY, HOLD, or SELL)
        7. Confidence score (0-100)
        8. 3-5 key factors driving your recommendation
        9. Entry and exit points
        10. Stop loss level
        
        Format your response as JSON with the following structure:
        {{
            "recommendation": "BUY/HOLD/SELL",
            "confidence_score": 0-100,
            "executive_summary": "...",
            "fundamental_analysis": "...",
            "technical_analysis": "...",
            "sentiment_analysis": "...",
            "risk_assessment": "...",
            "key_factors": ["factor1", "factor2", "factor3"],
            "entry_points": [price1, price2],
            "exit_points": [price1, price2],
            "stop_loss": price
        }}
        """
    
    async def check_openai_health(self) -> bool:
        """
        Check if OpenAI is healthy and responsive.
        """
        try:
            response = await asyncio.wait_for(
                self.openai_client.chat.completions.create(
                    model=self.openai_model,
                    messages=[{"role": "user", "content": "test"}],
                    max_tokens=5,
                ),
                timeout=5
            )
            return True
        except Exception as e:
            logger.error(f"OpenAI health check failed: {e}")
            return False
    
    async def check_anthropic_health(self) -> bool:
        """
        Check if Anthropic is healthy and responsive.
        """
        try:
            response = await asyncio.wait_for(
                self.anthropic_client.messages.create(
                    model=self.anthropic_model,
                    max_tokens=5,
                    messages=[{"role": "user", "content": "test"}]
                ),
                timeout=5
            )
            return True
        except Exception as e:
            logger.error(f"Anthropic health check failed: {e}")
            return False