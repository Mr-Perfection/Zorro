"""
Alpaca API client manager for papertrading module.
"""

import logging
from typing import Optional

try:
    from alpaca.trading.client import TradingClient
    from alpaca.trading.requests import MarketOrderRequest, LimitOrderRequest, GetOrdersRequest
    from alpaca.trading.enums import OrderSide, TimeInForce, OrderStatus
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockLatestQuoteRequest
    from alpaca.common.exceptions import APIError
except ImportError:
    raise ImportError(
        "alpaca-py library is required for paper trading. "
        "Install it with: pip install alpaca-py>=0.42.0"
    )

from .exceptions import AlpacaConnectionError, OrderExecutionError, AccountValidationError

logger = logging.getLogger(__name__)


class AlpacaManager:
    """Manages Alpaca API interactions for paper trading."""

    def __init__(self, api_key: str, secret_key: str, paper: bool = True):
        """
        Initialize Alpaca manager.
        
        Args:
            api_key: Alpaca API key
            secret_key: Alpaca secret key
            paper: Whether to use paper trading environment
        """
        self.api_key = api_key
        self.secret_key = secret_key
        self.paper = paper
        
        # Initialize clients
        try:
            self.trading_client = TradingClient(
                api_key=api_key,
                secret_key=secret_key,
                paper=paper
            )
            
            self.data_client = StockHistoricalDataClient(
                api_key=api_key,
                secret_key=secret_key
            )
            
            logger.info(f"Initialized Alpaca {'paper' if paper else 'live'} trading client")
            
        except Exception as e:
            raise AlpacaConnectionError(f"Failed to initialize Alpaca clients: {e}")
        
        # Validate connection
        self._validate_connection()

    def _validate_connection(self) -> None:
        """Validate connection to Alpaca API."""
        try:
            account = self.trading_client.get_account()
            logger.info(f"Connected to Alpaca account: {account.account_number}")
            
            if account.status != 'ACTIVE':
                raise AccountValidationError(f"Account status is {account.status}, expected ACTIVE")
            
            if not account.trading_blocked:
                logger.info("Account is active and ready for trading")
            else:
                logger.warning("Account trading is blocked")
                
        except APIError as e:
            raise AlpacaConnectionError(f"Failed to validate Alpaca connection: {e}")
        except Exception as e:
            raise AlpacaConnectionError(f"Unexpected error validating connection: {e}")

    def get_account_info(self):
        """Get current account information."""
        try:
            return self.trading_client.get_account()
        except APIError as e:
            raise AlpacaConnectionError(f"Failed to get account info: {e}")

    def get_positions(self):
        """Get current positions."""
        try:
            return self.trading_client.get_all_positions()
        except APIError as e:
            raise AlpacaConnectionError(f"Failed to get positions: {e}")

    def get_position(self, symbol: str):
        """Get position for a specific symbol."""
        try:
            return self.trading_client.get_open_position(symbol)
        except APIError as e:
            if "position does not exist" in str(e).lower():
                return None
            raise AlpacaConnectionError(f"Failed to get position for {symbol}: {e}")

    def get_current_price(self, symbol: str) -> float:
        """Get current price for a symbol."""
        try:
            request = StockLatestQuoteRequest(symbol_or_symbols=[symbol])
            quotes = self.data_client.get_stock_latest_quote(request)
            
            if symbol in quotes:
                quote = quotes[symbol]
                # Use bid-ask midpoint for more accurate pricing
                bid = float(quote.bid_price)
                ask = float(quote.ask_price)
                
                if bid > 0 and ask > 0:
                    return (bid + ask) / 2.0
                elif ask > 0:
                    return ask
                elif bid > 0:
                    return bid
                else:
                    raise AlpacaConnectionError(f"No valid price data for {symbol}")
            else:
                raise AlpacaConnectionError(f"No quote data found for {symbol}")
                
        except APIError as e:
            raise AlpacaConnectionError(f"Failed to get current price for {symbol}: {e}")

    def submit_market_order(self, symbol: str, side: OrderSide, qty: float, time_in_force: TimeInForce = TimeInForce.DAY):
        """
        Submit a market order.
        
        Args:
            symbol: Stock symbol
            side: OrderSide enum (OrderSide.BUY or OrderSide.SELL)
            qty: Number of shares
            time_in_force: TimeInForce enum
            
        Returns:
            Order object from Alpaca
        """
        try:
            if qty <= 0:
                raise ValueError(f"Invalid quantity: {qty}. Must be positive")
            
            # Create and submit order
            order_request = MarketOrderRequest(
                symbol=symbol,
                qty=qty,
                side=side,
                time_in_force=time_in_force
            )
            
            order = self.trading_client.submit_order(order_request)
            logger.info(f"Submitted market order: {side} {qty} {symbol}")
            
            return order
            
        except APIError as e:
            raise OrderExecutionError(f"Failed to submit market order: {e}")
        except Exception as e:
            raise OrderExecutionError(f"Unexpected error submitting order: {e}")

    def submit_limit_order(self, symbol: str, side: OrderSide, qty: float, limit_price: float, time_in_force: TimeInForce = TimeInForce.DAY):
        """
        Submit a limit order.
        
        Args:
            symbol: Stock symbol
            side: OrderSide enum (OrderSide.BUY or OrderSide.SELL)
            qty: Number of shares
            limit_price: Limit price
            time_in_force: TimeInForce enum
            
        Returns:
            Order object from Alpaca
        """
        try:
            if qty <= 0:
                raise ValueError(f"Invalid quantity: {qty}. Must be positive")
            
            if limit_price <= 0:
                raise ValueError(f"Invalid limit price: {limit_price}. Must be positive")
            
            # Create and submit order
            order_request = LimitOrderRequest(
                symbol=symbol,
                qty=qty,
                side=side,
                time_in_force=time_in_force,
                limit_price=limit_price
            )
            
            order = self.trading_client.submit_order(order_request)
            logger.info(f"Submitted limit order: {side} {qty} {symbol} @ ${limit_price}")
            
            return order
            
        except APIError as e:
            raise OrderExecutionError(f"Failed to submit limit order: {e}")
        except Exception as e:
            raise OrderExecutionError(f"Unexpected error submitting order: {e}")

    def get_order(self, order_id: str):
        """Get order by ID."""
        try:
            return self.trading_client.get_order_by_id(order_id)
        except APIError as e:
            raise AlpacaConnectionError(f"Failed to get order {order_id}: {e}")

    def get_orders(self, status: Optional[OrderStatus] = None, limit: int = 100):
        """
        Get orders with optional filtering.
        
        Args:
            status: OrderStatus enum filter
            limit: Maximum number of orders to return
            
        Returns:
            List of order objects
        """
        try:
            request_params = {'limit': limit}
            
            if status:
                request_params['status'] = status
            
            request = GetOrdersRequest(**request_params)
            return self.trading_client.get_orders(request)
            
        except APIError as e:
            raise AlpacaConnectionError(f"Failed to get orders: {e}")

    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order by ID."""
        try:
            self.trading_client.cancel_order_by_id(order_id)
            logger.info(f"Cancelled order {order_id}")
            return True
        except APIError as e:
            logger.error(f"Failed to cancel order {order_id}: {e}")
            return False

    def is_market_open(self) -> bool:
        """Check if market is currently open."""
        try:
            clock = self.trading_client.get_clock()
            return clock.is_open
        except APIError as e:
            logger.error(f"Failed to get market status: {e}")
            return False

    def get_market_status(self):
        """Get detailed market status."""
        try:
            return self.trading_client.get_clock()
        except APIError as e:
            raise AlpacaConnectionError(f"Failed to get market status: {e}")