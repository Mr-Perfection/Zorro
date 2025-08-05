"""
Backtrading module for showmethemoney trading framework.

This module provides comprehensive backtesting functionality for LLM-powered
trading decisions with paper trading simulation, portfolio management,
and detailed reporting.
"""

from .engine import BacktradingEngine
from .portfolio import PortfolioManager
from .executor import TradingExecutor
from .cost_tracker import CostTracker
from .reporter import ReportGenerator
from .config import ConfigManager

__version__ = "1.0.0"
__all__ = [
    "BacktradingEngine",
    "PortfolioManager", 
    "TradingExecutor",
    "CostTracker",
    "ReportGenerator",
    "ConfigManager"
]