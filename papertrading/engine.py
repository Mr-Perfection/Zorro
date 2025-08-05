"""
Main paper trading engine that orchestrates real-time trading with Alpaca.
"""

import logging
import sys
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from datetime import datetime, date

# Add TradingAgents to path
project_root = Path(__file__).parent.parent.absolute()
trading_agents_path = project_root / "TradingAgents"
sys.path.insert(0, str(trading_agents_path))

from tradingagents.graph.trading_graph import TradingAgentsGraph
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.models  import TradeAccount

# Import existing backtrading components
from backtrading.executor import TradingExecutor
from backtrading.cost_tracker import CostTracker

# Import shared constants
from constants import DEFAULT_LLM_RATES, DEFAULT_LLM_MODEL, TradingAction, RequestType

from .config import PaperTradingConfig
from .alpaca_client import AlpacaManager
from .exceptions import PaperTradingError

logger = logging.getLogger(__name__)


class PaperTradingEngine:
    """Main engine for real-time paper trading with LLM agents and Alpaca."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize paper trading engine.
        
        Args:
            config_path: Path to configuration file
        """
        self.config = PaperTradingConfig(config_path)
        self.setup_logging()
        
        # Initialize components
        self.alpaca_manager = None
        self.trading_agents = None
        self.cost_tracker = None
        self.executor = None
        
        # Session tracking
        self.session_orders = []
        self.session_start_time = datetime.now()
        
        logger.info("PaperTradingEngine initialized")

    def setup_logging(self) -> None:
        """Setup logging configuration."""
        log_level = self.config.get_logging_level()
        log_to_file = self.config.should_log_to_file()
        log_filename = self.config.get_log_filename()
        
        # Configure logging
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        handlers = [logging.StreamHandler()]
        if log_to_file:
            handlers.append(logging.FileHandler(log_filename))
        
        logging.basicConfig(
            level=getattr(logging, log_level),
            format=log_format,
            handlers=handlers,
            force=True  # Override existing configuration
        )

    def initialize_components(self) -> None:
        """Initialize all paper trading components."""
        try:
            # Initialize Alpaca manager
            api_key = self.config.get_alpaca_api_key()
            secret_key = self.config.get_alpaca_secret_key()
            paper = self.config.is_paper_trading()
            
            self.alpaca_manager = AlpacaManager(api_key, secret_key, paper)
            
            # Initialize cost tracker with shared default rates
            llm_cost_config = {
                'track_actual_usage': True,
                'cost_estimation': DEFAULT_LLM_RATES
            }
            self.cost_tracker = CostTracker(llm_cost_config)
            
            # Initialize trading executor
            executor_config = {
                'portfolio': {
                    'position_size_pct': self.config.get_max_position_size_pct()
                }
            }
            
            self.executor = PaperTradingExecutor(self.alpaca_manager, executor_config)
            
            # Initialize TradingAgents with default config
            import os
            ta_config = {
                "project_dir": os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
                "results_dir": os.getenv("TRADINGAGENTS_RESULTS_DIR", "./results"),
                "data_dir": "./data",
                "data_cache_dir": "./dataflows/data_cache",
                # LLM settings
                "llm_provider": "openai",
                "deep_think_llm": "o4-mini",
                "quick_think_llm": "gpt-4o-mini",
                "backend_url": "https://api.openai.com/v1",
                # Debate and discussion settings
                "max_debate_rounds": 1,
                "max_risk_discuss_rounds": 1,
                "max_recur_limit": 100,
                # Tool settings
                "online_tools": True,
            }

            self.trading_agents = TradingAgentsGraph(
                debug=True,
                config=ta_config
            )
            
            logger.info("All components initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize components: {e}")
            raise PaperTradingError(f"Component initialization failed: {e}")

    def run_agent_analysis(self, ticker: str, trade_date: date) -> Tuple[Dict[str, Any], str]:
        """
        Run TradingAgents analysis for a specific ticker and date.
        
        Args:
            ticker: Stock ticker symbol
            trade_date: Date for analysis
            
        Returns:
            Tuple of (full_state, final_decision)
        """
        try:
            logger.info(f"Running agent analysis for {ticker} on {trade_date}")
            
            # Run the trading agents graph
            final_state, processed_decision = self.trading_agents.propagate(
                ticker, trade_date.strftime('%Y-%m-%d')
            )
            
            # Track LLM costs (simplified estimation)
            total_input_text = ""
            total_output_text = ""
            
            for key, value in final_state.items():
                if isinstance(value, str):
                    if key.endswith('_report') or key.endswith('_decision'):
                        total_output_text += value + " "
                    else:
                        total_input_text += value + " "
            
            # Record estimated LLM usage
            self.cost_tracker.estimate_usage_from_text(
                model=DEFAULT_LLM_MODEL,
                input_text=total_input_text,
                output_text=total_output_text,
                timestamp=datetime.combine(trade_date, datetime.min.time()),
                ticker=ticker,
                request_type=RequestType.TRADING_ANALYSIS.value
            )
            
            logger.info(f"Completed agent analysis for {ticker} on {trade_date}")
            return final_state, final_state.get('final_trade_decision', processed_decision)
            
        except Exception as e:
            logger.error(f"Error running agent analysis for {ticker} on {trade_date}: {e}")
            return {}, "HOLD"

    def execute_trade(self, ticker: str, current_date: Optional[date] = None) -> Dict[str, Any]:
        """
        Execute a single trade for a ticker.
        
        Args:
            ticker: Stock ticker symbol
            current_date: Date for analysis (defaults to today)
            
        Returns:
            Execution results dictionary
        """
        if current_date is None:
            current_date = date.today()
        
        try:
            # Check if market is open (if configured to only trade during market hours)
            if self.config.is_market_hours_only() and not self.alpaca_manager.is_market_open():
                return {
                    'success': False,
                    'message': 'Market is closed and market_hours_only is enabled',
                    'ticker': ticker,
                    'timestamp': datetime.now().isoformat()
                }
            
            # Get current market data
            try:
                current_price = self.alpaca_manager.get_current_price(ticker)
            except Exception as e:
                return {
                    'success': False,
                    'message': f'Failed to get current price: {e}',
                    'ticker': ticker,
                    'timestamp': datetime.now().isoformat()
                }
            
            # Run agent analysis
            agent_state, trading_decision = self.run_agent_analysis(ticker, current_date)
            
            # Execute the trading decision
            execution_result = self.executor.execute_decision(
                trading_decision,
                ticker,
                current_price,
                datetime.now()
            )
            
            # Store execution results
            result = {
                'success': execution_result[0],
                'message': execution_result[1],
                'ticker': ticker,
                'decision': trading_decision,
                'current_price': current_price,
                'timestamp': datetime.now().isoformat(),
                'agent_state': agent_state
            }
            
            # Track session orders
            if execution_result[0] and ('BUY' in execution_result[1] or 'SELL' in execution_result[1]):
                self.session_orders.append(result)
            
            logger.info(f"Trade execution completed for {ticker}: {execution_result[1]}")
            return result
            
        except Exception as e:
            error_msg = f"Error executing trade for {ticker}: {e}"
            logger.error(error_msg)
            return {
                'success': False,
                'message': error_msg,
                'ticker': ticker,
                'timestamp': datetime.now().isoformat()
            }

    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get current portfolio summary from Alpaca."""
        try:
            account: TradeAccount = self.alpaca_manager.get_account_info()
            positions = self.alpaca_manager.get_positions()
            
            return {
                'account_value': float(account.portfolio_value) if account.portfolio_value else 0.0,
                'buying_power': float(account.buying_power) if account.buying_power else 0.0,
                'cash': float(account.cash) if account.cash else 0.0,
                'equity': float(account.equity) if account.equity else 0.0,
                'long_market_value': float(account.long_market_value) if account.long_market_value else 0.0,
                'daytrade_count': account.daytrade_count or 0,
                'pattern_day_trader': account.pattern_day_trader or False,  
                'positions_count': len(positions),
                'positions': [
                    {
                        'symbol': pos.symbol,
                        'qty': float(pos.qty),
                        'market_value': float(pos.market_value) if pos.market_value else 0.0,
                        'unrealized_pl': float(pos.unrealized_pl) if pos.unrealized_pl else 0.0,
                        'unrealized_plpc': float(pos.unrealized_plpc) * 100 if pos.unrealized_plpc else 0.0
                    }
                    for pos in positions
                ],
                'session_orders_count': len(self.session_orders),
                'session_start_time': self.session_start_time.isoformat(),
                'paper_trading': self.alpaca_manager.paper
            }
            
        except Exception as e:
            logger.error(f"Error getting portfolio summary: {e}")
            raise PaperTradingError(f"Failed to get portfolio summary: {e}")

    def get_session_summary(self) -> Dict[str, Any]:
        """Get summary of current trading session."""
        try:
            cost_summary = self.cost_tracker.get_usage_summary()
            portfolio_summary = self.get_portfolio_summary()
            
            return {
                'session_start': self.session_start_time.isoformat(),
                'session_duration_minutes': (datetime.now() - self.session_start_time).total_seconds() / 60,
                'total_orders': len(self.session_orders),
                'successful_orders': len([o for o in self.session_orders if o['success']]),
                'failed_orders': len([o for o in self.session_orders if not o['success']]),
                'llm_costs': cost_summary,
                'portfolio': portfolio_summary,
                'last_orders': self.session_orders[-5:] if self.session_orders else []
            }
            
        except Exception as e:
            logger.error(f"Error getting session summary: {e}")
            return {
                'error': str(e),
                'session_start': self.session_start_time.isoformat(),
                'total_orders': len(self.session_orders)
            }


class PaperTradingExecutor:
    """Adapter to use existing TradingExecutor logic with Alpaca."""
    
    def __init__(self, alpaca_manager: AlpacaManager, config: Dict[str, Any]):
        """
        Initialize paper trading executor.
        
        Args:
            alpaca_manager: AlpacaManager instance
            config: Configuration dictionary
        """
        self.alpaca = alpaca_manager
        self.config = config
        self.default_position_size = config.get('portfolio', {}).get('position_size_pct', 0.10)
        
        # Reuse decision parsing patterns from backtrading
        self.executor = TradingExecutor(None, config)  # No portfolio manager needed

    def execute_decision(self, decision_text: str, ticker: str, current_price: float, timestamp: datetime) -> Tuple[bool, str]:
        """
        Execute a trading decision using Alpaca.
        
        Args:
            decision_text: Raw LLM decision text
            ticker: Stock ticker
            current_price: Current stock price
            timestamp: Decision timestamp
            
        Returns:
            Tuple of (success, message)
        """
        try:
            # Parse the decision using existing logic
            decision = self.executor.parse_llm_decision(decision_text, ticker)
            
            if decision.action == TradingAction.HOLD:
                return True, f"HOLD decision for {ticker} - no action taken"
            
            # Calculate position size based on account info
            account = self.alpaca.get_account_info()
            portfolio_value = float(account.portfolio_value) if account.portfolio_value else 0.0
            position_size_pct = decision.position_size_pct or self.default_position_size
            
            target_value = portfolio_value * position_size_pct
            quantity = int(target_value / current_price)
            
            if quantity <= 0:
                return True, f"{decision.action.value} decision for {ticker} - no shares to trade"
            
            # Execute the trade with Alpaca  
            if decision.action == TradingAction.BUY:
                # Check buying power
                buying_power = float(account.buying_power) if account.buying_power else 0.0
                required_value = quantity * current_price
                
                if required_value > buying_power:
                    # Adjust quantity to available buying power
                    quantity = int(buying_power / current_price)
                    if quantity <= 0:
                        return False, f"Insufficient buying power for {ticker}"
                
                order = self.alpaca.submit_market_order(ticker, OrderSide.BUY, quantity, TimeInForce.DAY)
                return True, f"✅ BUY {quantity} shares of {ticker} @ ${current_price:.2f} (Order ID: {order.id})"
                
            elif decision.action == TradingAction.SELL:
                # Check current position
                position = self.alpaca.get_position(ticker)
                if not position:
                    return False, f"No position in {ticker} to sell"
                
                # Sell the entire position or requested quantity (whichever is smaller)
                available_qty = float(position.qty)
                sell_qty = min(quantity, available_qty)
                
                if sell_qty <= 0:
                    return False, f"No shares available to sell for {ticker}"
                
                order = self.alpaca.submit_market_order(ticker, OrderSide.SELL, sell_qty, TimeInForce.DAY)
                return True, f"✅ SELL {sell_qty} shares of {ticker} @ ${current_price:.2f} (Order ID: {order.id})"
            
            else:
                return False, f"Unknown action: {decision.action.value}"
                
        except Exception as e:
            error_msg = f"Error executing decision for {ticker}: {e}"
            logger.error(error_msg)
            return False, error_msg