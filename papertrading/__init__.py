"""
Papertrading module for showmethemoney trading framework.

This module provides real-time paper trading functionality using Alpaca's
paper trading API, allowing users to connect their own accounts and execute
live trades based on LLM agent decisions.
"""

from .engine import PaperTradingEngine
from .alpaca_client import AlpacaManager
from .config import PaperTradingConfig
from .exceptions import PaperTradingError, AlpacaConnectionError, OrderExecutionError

__version__ = "1.0.0"
__all__ = [
    "PaperTradingEngine",
    "AlpacaManager", 
    "PaperTradingConfig",
    "PaperTradingError",
    "AlpacaConnectionError",
    "OrderExecutionError"
]