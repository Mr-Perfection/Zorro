"""
Portfolio management for backtrading system.
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import date, datetime
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class Position:
    """Represents a stock position in the portfolio."""
    ticker: str
    quantity: int
    avg_cost: float
    current_price: float = 0.0
    entry_date: Optional[date] = None
    
    @property
    def market_value(self) -> float:
        """Current market value of the position."""
        return self.quantity * self.current_price
    
    @property
    def cost_basis(self) -> float:
        """Total cost basis of the position."""
        return self.quantity * self.avg_cost
    
    @property
    def unrealized_pnl(self) -> float:
        """Unrealized profit/loss of the position."""
        return self.market_value - self.cost_basis
    
    @property
    def unrealized_pnl_pct(self) -> float:
        """Unrealized profit/loss percentage."""
        if self.cost_basis == 0:
            return 0.0
        return (self.unrealized_pnl / self.cost_basis) * 100


@dataclass
class Trade:
    """Represents a completed trade."""
    ticker: str
    action: str  # 'BUY' or 'SELL'
    quantity: int
    price: float
    timestamp: datetime
    commission: float = 0.0
    sec_fee: float = 0.0
    
    @property
    def gross_amount(self) -> float:
        """Gross trade amount before fees."""
        return self.quantity * self.price
    
    @property
    def net_amount(self) -> float:
        """Net trade amount after fees."""
        if self.action == 'BUY':
            return -(self.gross_amount + self.commission + self.sec_fee)
        else:  # SELL
            return self.gross_amount - self.commission - self.sec_fee


class PortfolioManager:
    """Manages portfolio positions, cash, and P&L tracking."""

    def __init__(self, starting_capital: float, fee_config: Dict):
        """
        Initialize portfolio manager.
        
        Args:
            starting_capital: Starting cash amount
            fee_config: Fee structure configuration
        """
        self.starting_capital = starting_capital
        self.cash = starting_capital
        self.positions: Dict[str, Position] = {}
        self.trades: List[Trade] = []
        self.fee_config = fee_config
        
        # Performance tracking
        self.daily_values: List[Tuple[date, float]] = []
        self.realized_pnl = 0.0
        
        logger.info(f"Portfolio initialized with ${starting_capital:,.2f}")

    def calculate_fees(self, ticker: str, quantity: int, price: float, action: str) -> Tuple[float, float]:
        """
        Calculate trading fees based on Interactive Brokers structure.
        
        Args:
            ticker: Stock ticker
            quantity: Number of shares 
            price: Price per share
            action: 'BUY' or 'SELL'
            
        Returns:
            Tuple of (commission, sec_fee)
        """
        # Commission: $0.005 per share, $1.00 minimum
        commission_per_share = self.fee_config.get('stock_commission_per_share', 0.005)
        min_commission = self.fee_config.get('minimum_commission', 1.00)
        
        commission = max(quantity * commission_per_share, min_commission)
        
        # SEC fee only applies to sells
        sec_fee = 0.0
        if action == 'SELL':
            sec_fee_rate = self.fee_config.get('sec_fee_rate', 0.0000278)
            gross_amount = quantity * price
            sec_fee = gross_amount * sec_fee_rate
        
        return commission, sec_fee

    def can_afford_purchase(self, ticker: str, quantity: int, price: float) -> bool:
        """
        Check if portfolio has enough cash for a purchase.
        
        Args:
            ticker: Stock ticker
            quantity: Number of shares
            price: Price per share
            
        Returns:
            True if purchase is affordable
        """
        commission, sec_fee = self.calculate_fees(ticker, quantity, price, 'BUY')
        total_cost = (quantity * price) + commission + sec_fee
        
        return self.cash >= total_cost

    def execute_buy(self, ticker: str, quantity: int, price: float, timestamp: datetime) -> bool:
        """
        Execute a buy order.
        
        Args:
            ticker: Stock ticker
            quantity: Number of shares to buy
            price: Price per share
            timestamp: Trade timestamp
            
        Returns:
            True if trade executed successfully
        """
        if quantity <= 0:
            logger.warning(f"Invalid buy quantity: {quantity}")
            return False
            
        commission, sec_fee = self.calculate_fees(ticker, quantity, price, 'BUY')
        total_cost = (quantity * price) + commission + sec_fee
        
        if not self.can_afford_purchase(ticker, quantity, price):
            logger.warning(f"Insufficient cash for {ticker} purchase: ${total_cost:.2f} needed, ${self.cash:.2f} available")
            return False
        
        # Execute trade
        self.cash -= total_cost
        
        # Update position
        if ticker in self.positions:
            # Add to existing position
            pos = self.positions[ticker]
            total_cost_basis = pos.cost_basis + (quantity * price)
            total_quantity = pos.quantity + quantity
            pos.avg_cost = total_cost_basis / total_quantity
            pos.quantity = total_quantity
        else:
            # Create new position
            self.positions[ticker] = Position(
                ticker=ticker,
                quantity=quantity,
                avg_cost=price,
                current_price=price,
                entry_date=timestamp.date()
            )
        
        # Record trade
        trade = Trade(
            ticker=ticker,
            action='BUY',
            quantity=quantity,
            price=price,
            timestamp=timestamp,
            commission=commission,
            sec_fee=sec_fee
        )
        self.trades.append(trade)
        
        logger.info(f"BUY {quantity} {ticker} @ ${price:.2f} (fees: ${commission + sec_fee:.2f})")
        return True

    def execute_sell(self, ticker: str, quantity: int, price: float, timestamp: datetime) -> bool:
        """
        Execute a sell order.
        
        Args:
            ticker: Stock ticker
            quantity: Number of shares to sell
            price: Price per share
            timestamp: Trade timestamp
            
        Returns:
            True if trade executed successfully
        """
        if quantity <= 0:
            logger.warning(f"Invalid sell quantity: {quantity}")
            return False
            
        if ticker not in self.positions:
            logger.warning(f"Cannot sell {ticker}: no position held")
            return False
            
        pos = self.positions[ticker]
        if pos.quantity < quantity:
            logger.warning(f"Cannot sell {quantity} {ticker}: only {pos.quantity} shares held")
            return False
        
        commission, sec_fee = self.calculate_fees(ticker, quantity, price, 'SELL')
        gross_proceeds = quantity * price
        net_proceeds = gross_proceeds - commission - sec_fee
        
        # Calculate realized P&L
        cost_basis_sold = quantity * pos.avg_cost
        realized_pnl = net_proceeds - cost_basis_sold
        self.realized_pnl += realized_pnl
        
        # Execute trade
        self.cash += net_proceeds
        
        # Update position
        pos.quantity -= quantity
        if pos.quantity == 0:
            del self.positions[ticker]
        
        # Record trade
        trade = Trade(
            ticker=ticker,
            action='SELL',
            quantity=quantity,
            price=price,
            timestamp=timestamp,
            commission=commission,
            sec_fee=sec_fee
        )
        self.trades.append(trade)
        
        logger.info(f"SELL {quantity} {ticker} @ ${price:.2f} (fees: ${commission + sec_fee:.2f}, P&L: ${realized_pnl:.2f})")
        return True

    def update_prices(self, price_data: Dict[str, float]) -> None:
        """
        Update current prices for all positions.
        
        Args:
            price_data: Dictionary mapping ticker to current price
        """
        for ticker, position in self.positions.items():
            if ticker in price_data:
                position.current_price = price_data[ticker]

    def get_portfolio_value(self) -> float:
        """Get total portfolio value (cash + positions)."""
        positions_value = sum(pos.market_value for pos in self.positions.values())
        return self.cash + positions_value

    def get_unrealized_pnl(self) -> float:
        """Get total unrealized P&L."""
        return sum(pos.unrealized_pnl for pos in self.positions.values())

    def get_total_pnl(self) -> float:
        """Get total P&L (realized + unrealized)."""
        return self.realized_pnl + self.get_unrealized_pnl()

    def get_total_return(self) -> float:
        """Get total return percentage."""
        current_value = self.get_portfolio_value()
        return ((current_value - self.starting_capital) / self.starting_capital) * 100

    def record_daily_value(self, date_val: date) -> None:
        """Record portfolio value for a specific date."""
        portfolio_value = self.get_portfolio_value()
        self.daily_values.append((date_val, portfolio_value))

    def get_position_size_dollars(self, percentage: float) -> float:
        """
        Calculate position size in dollars based on percentage of portfolio.
        
        Args:
            percentage: Percentage of portfolio (0.0 to 1.0)
            
        Returns:
            Dollar amount for position sizing
        """
        portfolio_value = self.get_portfolio_value()
        return portfolio_value * percentage

    def calculate_max_shares(self, ticker: str, price: float, percentage: float) -> int:
        """
        Calculate maximum shares that can be purchased for a given percentage.
        
        Args:
            ticker: Stock ticker
            price: Price per share
            percentage: Percentage of portfolio to allocate
            
        Returns:
            Maximum number of shares
        """
        target_dollars = self.get_position_size_dollars(percentage)
        commission, sec_fee = self.calculate_fees(ticker, 1, price, 'BUY')
        
        # Account for per-share commission in calculation
        effective_price = price + (commission / 1)  # Rough approximation
        max_shares = int(target_dollars / effective_price)
        
        # Verify we can actually afford this many shares
        if not self.can_afford_purchase(ticker, max_shares, price):
            # Reduce shares until affordable
            while max_shares > 0 and not self.can_afford_purchase(ticker, max_shares, price):
                max_shares -= 1
                
        return max_shares

    def get_portfolio_summary(self) -> Dict:
        """Get comprehensive portfolio summary."""
        total_value = self.get_portfolio_value()
        
        return {
            'starting_capital': self.starting_capital,
            'current_cash': self.cash,
            'positions_value': sum(pos.market_value for pos in self.positions.values()),
            'total_value': total_value,
            'total_return_pct': self.get_total_return(),
            'realized_pnl': self.realized_pnl,
            'unrealized_pnl': self.get_unrealized_pnl(),
            'total_pnl': self.get_total_pnl(),
            'num_positions': len(self.positions),
            'num_trades': len(self.trades),
            'positions': {ticker: {
                'quantity': pos.quantity,
                'avg_cost': pos.avg_cost,
                'current_price': pos.current_price,
                'market_value': pos.market_value,
                'unrealized_pnl': pos.unrealized_pnl,
                'unrealized_pnl_pct': pos.unrealized_pnl_pct
            } for ticker, pos in self.positions.items()}
        }

    def get_trades_dataframe(self) -> pd.DataFrame:
        """Get trades as a pandas DataFrame."""
        if not self.trades:
            return pd.DataFrame()
            
        trades_data = []
        for trade in self.trades:
            trades_data.append({
                'timestamp': trade.timestamp,
                'ticker': trade.ticker,
                'action': trade.action,
                'quantity': trade.quantity,
                'price': trade.price,
                'gross_amount': trade.gross_amount,
                'commission': trade.commission,
                'sec_fee': trade.sec_fee,
                'net_amount': trade.net_amount
            })
            
        return pd.DataFrame(trades_data)