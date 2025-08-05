"""
Shared constants for showmethemoney trading framework.
"""

from enum import Enum
from typing import Dict

# LLM Cost Constants (per 1K tokens) - updated based on 2024 pricing
DEFAULT_LLM_RATES: Dict[str, Dict[str, float]] = {
    'gpt-4-turbo': {'input': 0.01, 'output': 0.03},
    'gpt-4o': {'input': 0.005, 'output': 0.015},
    'gpt-4o-mini': {'input': 0.00015, 'output': 0.0006},
    'o4-mini': {'input': 0.00015, 'output': 0.0006},  # Alias for gpt-4o-mini
    'claude-3-5-sonnet': {'input': 0.003, 'output': 0.015},
    'claude-3-haiku': {'input': 0.00025, 'output': 0.00125},
    'gemini-pro': {'input': 0.0005, 'output': 0.0015}
}


class TradingAction(Enum):
    """Trading action types."""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class RequestType(Enum):
    """LLM request types for cost tracking."""
    TRADING_ANALYSIS = "trading_analysis"
    MARKET_ANALYSIS = "market_analysis"
    TRADING_DECISION = "trading_decision"
    RESEARCH = "research"
    RISK_ASSESSMENT = "risk_assessment"


# Default model for LLM operations
DEFAULT_LLM_MODEL = 'gpt-4o-mini'