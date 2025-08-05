"""
Custom exceptions for papertrading module.
"""


class PaperTradingError(Exception):
    """Base exception for paper trading related errors."""
    pass


class AlpacaConnectionError(PaperTradingError):
    """Raised when there's an issue connecting to Alpaca API."""
    pass


class OrderExecutionError(PaperTradingError):
    """Raised when there's an issue executing an order."""
    pass


class ConfigurationError(PaperTradingError):
    """Raised when there's an issue with configuration."""
    pass


class AccountValidationError(PaperTradingError):
    """Raised when account validation fails."""
    pass