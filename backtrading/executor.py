"""
Trading executor for processing LLM decisions into actual trades.
"""

import logging
import re
from typing import Dict, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass

from constants import TradingAction
from .portfolio import PortfolioManager

logger = logging.getLogger(__name__)


@dataclass
class TradingDecision:
    """Represents a parsed trading decision from LLM agents."""
    action: TradingAction
    ticker: str
    confidence: float = 0.0
    reasoning: str = ""
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    position_size_pct: Optional[float] = None


class TradingExecutor:
    """Executes trades based on LLM agent decisions."""

    def __init__(self, portfolio_manager: PortfolioManager, config: Dict[str, Any]):
        """
        Initialize trading executor.
        
        Args:
            portfolio_manager: Portfolio manager instance
            config: Configuration dictionary
        """
        self.portfolio = portfolio_manager
        self.config = config
        self.default_position_size = config.get('portfolio', {}).get('position_size_pct', 0.10)
        
        # Decision parsing patterns
        self.decision_patterns = {
            'action': [
                r'FINAL TRANSACTION PROPOSAL:\s*\*\*([A-Z]+)\*\*',
                r'Final Verdict:\s*([A-Z]+)',
                r'Recommendation:\s*([A-Z]+)',
                r'TRANSACTION PROPOSAL:\s*([A-Z]+)',
                r'Decision:\s*([A-Z]+)',
            ],
            'confidence': [
                r'confidence[:\s]+(\d+(?:\.\d+)?)',
                r'conviction[:\s]+(\d+(?:\.\d+)?)',
            ],
            'position_size': [
                r'position[:\s]+(\d+(?:\.\d+)?)%',
                r'allocation[:\s]+(\d+(?:\.\d+)?)%',
                r'size[:\s]+(\d+(?:\.\d+)?)%',
            ]
        }

    def parse_llm_decision(self, decision_text: str, ticker: str) -> TradingDecision:
        """
        Parse LLM decision text into structured format.
        
        Args:
            decision_text: Raw decision text from LLM
            ticker: Stock ticker symbol
            
        Returns:
            Parsed trading decision
        """
        decision = TradingDecision(action=TradingAction.HOLD, ticker=ticker, reasoning=decision_text)
        
        try:
            # Extract action (BUY/SELL/HOLD)
            action_found = False
            for pattern in self.decision_patterns['action']:
                match = re.search(pattern, decision_text, re.IGNORECASE)
                if match:
                    action_str = match.group(1).upper()
                    if action_str == 'BUY':
                        decision.action = TradingAction.BUY
                    elif action_str == 'SELL':
                        decision.action = TradingAction.SELL
                    else:
                        decision.action = TradingAction.HOLD
                    action_found = True
                    break
            
            if not action_found:
                # Fallback: look for common action words
                decision_text_upper = decision_text.upper()
                if 'BUY' in decision_text_upper and 'BUY' not in ['BUYBACK', 'BUYING']:
                    decision.action = TradingAction.BUY
                elif 'SELL' in decision_text_upper:
                    decision.action = TradingAction.SELL
                else:
                    decision.action = TradingAction.HOLD
            
            # Extract confidence if available
            for pattern in self.decision_patterns['confidence']:
                match = re.search(pattern, decision_text, re.IGNORECASE)
                if match:
                    confidence = float(match.group(1))
                    # Normalize to 0-1 range if needed
                    if confidence > 1:
                        confidence = confidence / 100
                    decision.confidence = confidence
                    break
            
            # Extract position size if specified
            for pattern in self.decision_patterns['position_size']:
                match = re.search(pattern, decision_text, re.IGNORECASE)
                if match:
                    size_pct = float(match.group(1)) / 100
                    decision.position_size_pct = size_pct
                    break
            
            logger.debug(f"Parsed decision for {ticker}: {decision.action} (confidence: {decision.confidence})")
            
        except Exception as e:
            logger.warning(f"Error parsing LLM decision: {e}")
            logger.warning(f"Decision text: {decision_text[:200]}...")
        
        return decision

    def calculate_position_size(self, decision: TradingDecision, current_price: float) -> int:
        """
        Calculate the number of shares to buy/sell based on decision and portfolio.
        
        Args:
            decision: Trading decision
            current_price: Current stock price
            
        Returns:
            Number of shares to trade
        """
        if decision.action == TradingAction.HOLD:
            return 0
        
        # Use specified position size or default
        position_size_pct = decision.position_size_pct or self.default_position_size
        
        if decision.action == TradingAction.BUY:
            # Calculate max shares we can buy with the allocated percentage
            max_shares = self.portfolio.calculate_max_shares(
                decision.ticker, current_price, position_size_pct
            )
            return max_shares
            
        elif decision.action == TradingAction.SELL:
            # Sell entire position by default (could be modified based on decision text)
            if decision.ticker in self.portfolio.positions:
                return self.portfolio.positions[decision.ticker].quantity
            else:
                logger.warning(f"Cannot sell {decision.ticker}: no position held")
                return 0
        
        return 0

    def execute_decision(
        self, 
        decision_text: str, 
        ticker: str, 
        current_price: float, 
        timestamp: datetime
    ) -> Tuple[bool, str]:
        """
        Execute a trading decision.
        
        Args:
            decision_text: Raw LLM decision text
            ticker: Stock ticker
            current_price: Current stock price
            timestamp: Decision timestamp
            
        Returns:
            Tuple of (success, message)
        """
        try:
            # Parse the decision
            decision = self.parse_llm_decision(decision_text, ticker)
            
            if decision.action == TradingAction.HOLD:
                return True, f"HOLD decision for {ticker} - no action taken"
            
            # Calculate position size
            quantity = self.calculate_position_size(decision, current_price)
            
            if quantity <= 0:
                return True, f"{decision.action.value} decision for {ticker} - no shares to trade"
            
            # Execute the trade
            if decision.action == TradingAction.BUY:
                success = self.portfolio.execute_buy(ticker, quantity, current_price, timestamp)
                action_msg = f"BUY {quantity} shares of {ticker} @ ${current_price:.2f}"
                
            elif decision.action == TradingAction.SELL:
                success = self.portfolio.execute_sell(ticker, quantity, current_price, timestamp)
                action_msg = f"SELL {quantity} shares of {ticker} @ ${current_price:.2f}"
            
            else:
                return False, f"Unknown action: {decision.action.value}"
            
            if success:
                return True, f"✅ {action_msg}"
            else:
                return False, f"❌ Failed to execute: {action_msg}"
                
        except Exception as e:
            error_msg = f"Error executing decision for {ticker}: {e}"
            logger.error(error_msg)
            return False, error_msg

    def validate_decision(self, decision: TradingDecision, current_price: float) -> Tuple[bool, str]:
        """
        Validate a trading decision before execution.
        
        Args:
            decision: Trading decision to validate
            current_price: Current stock price
            
        Returns:
            Tuple of (is_valid, validation_message)
        """
        if decision.action not in [TradingAction.BUY, TradingAction.SELL, TradingAction.HOLD]:
            return False, f"Invalid action: {decision.action.value}"
        
        if decision.action == TradingAction.BUY:
            # Check if we have enough cash
            quantity = self.calculate_position_size(decision, current_price)
            if quantity <= 0:
                return False, "Insufficient funds for purchase"
            
            if not self.portfolio.can_afford_purchase(decision.ticker, quantity, current_price):
                return False, "Insufficient cash for purchase after fees"
        
        elif decision.action == TradingAction.SELL:
            # Check if we have the position
            if decision.ticker not in self.portfolio.positions:
                return False, f"No position held in {decision.ticker}"
            
            quantity = self.calculate_position_size(decision, current_price)
            if quantity <= 0:
                return False, "No shares to sell"
        
        return True, "Decision is valid"

    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of all executed trades."""
        trades_df = self.portfolio.get_trades_dataframe()
        
        if trades_df.empty:
            return {
                'total_trades': 0,
                'buy_trades': 0,
                'sell_trades': 0,
                'total_commission': 0.0,
                'total_sec_fees': 0.0,
                'net_trading_amount': 0.0
            }
        
        return {
            'total_trades': len(trades_df),
            'buy_trades': len(trades_df[trades_df['action'] == 'BUY']),
            'sell_trades': len(trades_df[trades_df['action'] == 'SELL']),
            'total_commission': trades_df['commission'].sum(),
            'total_sec_fees': trades_df['sec_fee'].sum(),
            'net_trading_amount': trades_df['net_amount'].sum(),
            'trades': trades_df.to_dict('records')
        }