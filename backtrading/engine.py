"""
Main backtrading engine that orchestrates the entire backtesting process.
"""

import logging
import sys
import os
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, date, timedelta
import pandas as pd
import yfinance as yf

# Add TradingAgents to path
project_root = Path(__file__).parent.parent.absolute()
trading_agents_path = project_root / "TradingAgents"
sys.path.insert(0, str(trading_agents_path))

from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

from .config import ConfigManager
from .portfolio import PortfolioManager
from .executor import TradingExecutor
from .cost_tracker import CostTracker
from .reporter import ReportGenerator

logger = logging.getLogger(__name__)


class BacktradingEngine:
    """Main engine for running backtests with LLM trading agents."""

    def __init__(self, config_path: str = "backtest_config.yaml"):
        """
        Initialize backtrading engine.
        
        Args:
            config_path: Path to configuration file
        """
        self.config_manager = ConfigManager(config_path)
        self.setup_logging()
        
        # Initialize components
        self.portfolio = None
        self.executor = None
        self.cost_tracker = None
        self.reporter = None
        self.trading_agents = None
        
        # Results storage
        self.results = {}
        self.price_data = {}
        
        logger.info("BacktradingEngine initialized")

    def setup_logging(self) -> None:
        """Setup logging configuration."""
        log_level = self.config_manager.get('logging.level', 'INFO')
        log_to_file = self.config_manager.get('logging.log_to_file', True)
        log_filename = self.config_manager.get('logging.log_filename', 'backtrading.log')
        
        # Configure logging
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        if log_to_file:
            logging.basicConfig(
                level=getattr(logging, log_level),
                format=log_format,
                handlers=[
                    logging.FileHandler(log_filename),
                    logging.StreamHandler()
                ]
            )
        else:
            logging.basicConfig(
                level=getattr(logging, log_level),
                format=log_format,
                handlers=[logging.StreamHandler()]
            )

    def initialize_components(self) -> None:
        """Initialize all backtesting components."""
        # Initialize portfolio
        starting_capital = self.config_manager.get_starting_capital()
        fee_config = self.config_manager.get_fee_structure()
        self.portfolio = PortfolioManager(starting_capital, fee_config)
        
        # Initialize cost tracker
        llm_cost_config = self.config_manager.get_llm_cost_config()
        self.cost_tracker = CostTracker(llm_cost_config)
        
        # Initialize trading executor
        self.executor = TradingExecutor(
            self.portfolio, 
            self.config_manager.config
        )
        
        # Initialize reporter
        self.reporter = ReportGenerator(
            self.portfolio,
            self.cost_tracker,
            self.config_manager.config
        )
        
        # Initialize TradingAgents with default config
        ta_config = DEFAULT_CONFIG.copy()
        self.trading_agents = TradingAgentsGraph(
            debug=False,  # Set to True for verbose output
            config=ta_config
        )
        
        logger.info("All components initialized successfully")

    def fetch_price_data(self, ticker: str, start_date: str, end_date: str, 
                        force_refresh: bool = False) -> pd.DataFrame:
        """
        Fetch historical price data for a ticker.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            force_refresh: Force refresh even if cached data exists
            
        Returns:
            DataFrame with price data
        """
        cache_key = f"{ticker}_{start_date}_{end_date}"
        
        # Check if we should use cached data
        if not force_refresh and cache_key in self.price_data:
            logger.info(f"Using cached price data for {ticker}")
            return self.price_data[cache_key]
        
        try:
            logger.info(f"Fetching price data for {ticker} from {start_date} to {end_date}")
            
            # Add buffer to ensure we have data for the entire period
            start_dt = datetime.strptime(start_date, '%Y-%m-%d') - timedelta(days=5)
            end_dt = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
            
            # Fetch data using yfinance
            stock = yf.Ticker(ticker)
            data = stock.history(
                start=start_dt.strftime('%Y-%m-%d'),
                end=end_dt.strftime('%Y-%m-%d'),
                interval='1d'
            )
            
            if data.empty:
                raise ValueError(f"No price data found for {ticker}")
            
            # Filter to exact date range
            mask = (data.index >= start_date) & (data.index <= end_date)
            data = data[mask]
            
            if data.empty:
                raise ValueError(f"No price data found for {ticker} in specified date range")
            
            # Cache the data
            self.price_data[cache_key] = data
            
            logger.info(f"Successfully fetched {len(data)} days of price data for {ticker}")
            return data
            
        except Exception as e:
            logger.error(f"Error fetching price data for {ticker}: {e}")
            raise

    def generate_trading_dates(self, start_date: str, end_date: str, 
                             frequency: str = 'daily') -> List[date]:
        """
        Generate list of trading dates based on frequency.
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            frequency: Trading frequency ('daily', 'weekly', 'custom')
            
        Returns:
            List of trading dates
        """
        start_dt = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_dt = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        dates = []
        
        if frequency == 'daily':
            current_date = start_dt
            while current_date <= end_dt:
                # Skip weekends (assuming we only trade on weekdays)
                if current_date.weekday() < 5:  # Monday = 0, Friday = 4
                    dates.append(current_date)
                current_date += timedelta(days=1)
                
        elif frequency == 'weekly':
            current_date = start_dt
            while current_date <= end_dt:
                if current_date.weekday() == 4:  # Friday
                    dates.append(current_date)
                current_date += timedelta(days=1)
                
        elif frequency == 'custom':
            custom_dates = self.config_manager.get('trading.custom_dates', [])
            for date_str in custom_dates:
                custom_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                if start_dt <= custom_date <= end_dt:
                    dates.append(custom_date)
        
        logger.info(f"Generated {len(dates)} trading dates with {frequency} frequency")
        return dates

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
            
            # Extract model information for cost tracking
            model_name = self.config_manager.get('llm_provider', 'gpt-4o-mini')
            
            # Estimate token usage from agent reports
            # This is a simplified estimation - in practice, you'd want to hook into
            # the actual API calls to get precise token counts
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
                model=model_name,
                input_text=total_input_text,
                output_text=total_output_text,
                timestamp=datetime.combine(trade_date, datetime.min.time()),
                ticker=ticker,
                request_type='trading_analysis'
            )
            
            logger.info(f"Completed agent analysis for {ticker} on {trade_date}")
            return final_state, final_state.get('final_trade_decision', processed_decision)
            
        except Exception as e:
            logger.error(f"Error running agent analysis for {ticker} on {trade_date}: {e}")
            return {}, "HOLD"

    def execute_backtest(self, ticker: str, start_date: str, end_date: str,
                        force_refresh: bool = False) -> Dict[str, Any]:
        """
        Execute a complete backtest for a ticker.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            force_refresh: Force refresh of price data
            
        Returns:
            Backtest results dictionary
        """
        logger.info(f"Starting backtest for {ticker} from {start_date} to {end_date}")
        
        try:
            # Initialize components if not already done
            if self.portfolio is None:
                self.initialize_components()
            
            # Fetch price data
            price_data = self.fetch_price_data(ticker, start_date, end_date, force_refresh)
            
            # Generate trading dates
            frequency = self.config_manager.get_trading_frequency()
            trading_dates = self.generate_trading_dates(start_date, end_date, frequency)
            
            # Filter trading dates to only include dates with price data
            available_dates = set(price_data.index.date)
            valid_trading_dates = [d for d in trading_dates if d in available_dates]
            
            logger.info(f"Executing backtest on {len(valid_trading_dates)} trading days")
            
            # Storage for agent reports
            all_agent_reports = {}
            
            # Execute trading on each date
            for i, trade_date in enumerate(valid_trading_dates):
                logger.info(f"Processing day {i+1}/{len(valid_trading_dates)}: {trade_date}")
                
                # Get current price
                try:
                    current_price = price_data.loc[price_data.index.date == trade_date, 'Close'].iloc[0]
                except IndexError:
                    logger.warning(f"No price data for {trade_date}, skipping")
                    continue
                
                # Update portfolio with current prices
                self.portfolio.update_prices({ticker: current_price})
                
                # Record daily portfolio value
                self.portfolio.record_daily_value(trade_date)
                
                # Run agent analysis
                agent_state, trading_decision = self.run_agent_analysis(ticker, trade_date)
                
                # Store agent reports
                all_agent_reports[trade_date.strftime('%Y-%m-%d')] = agent_state
                
                # Execute trading decision
                success, message = self.executor.execute_decision(
                    trading_decision,
                    ticker,
                    current_price,
                    datetime.combine(trade_date, datetime.min.time())
                )
                
                logger.info(f"Trade execution: {message}")
                
                # Update portfolio with current prices after potential trades
                self.portfolio.update_prices({ticker: current_price})
            
            # Calculate final metrics and generate reports
            results_dir = self.reporter.save_results(
                ticker, start_date, end_date, price_data, all_agent_reports
            )
            
            # Prepare results summary
            portfolio_summary = self.portfolio.get_portfolio_summary()
            cost_summary = self.cost_tracker.get_usage_summary()
            execution_summary = self.executor.get_execution_summary()
            
            results = {
                'ticker': ticker,
                'start_date': start_date,
                'end_date': end_date,
                'results_dir': results_dir,
                'portfolio_summary': portfolio_summary,
                'cost_summary': cost_summary,
                'execution_summary': execution_summary,
                'metrics': self.reporter.metrics
            }
            
            logger.info(f"Backtest completed successfully for {ticker}")
            logger.info(f"Results saved to: {results_dir}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error executing backtest for {ticker}: {e}")
            raise

    def run_multiple_backtests(self, tickers: List[str], start_date: str, end_date: str,
                              force_refresh: bool = False) -> Dict[str, Any]:
        """
        Run backtests for multiple tickers.
        
        Args:
            tickers: List of ticker symbols
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            force_refresh: Force refresh of price data
            
        Returns:
            Dictionary of results for each ticker
        """
        logger.info(f"Running backtests for {len(tickers)} tickers: {', '.join(tickers)}")
        
        all_results = {}
        results_dirs = []
        
        for ticker in tickers:
            try:
                # Reset components for each ticker
                self.initialize_components()
                
                # Run backtest
                results = self.execute_backtest(ticker, start_date, end_date, force_refresh)
                all_results[ticker] = results
                results_dirs.append(results['results_dir'])
                
                logger.info(f"Completed backtest for {ticker}")
                
            except Exception as e:
                logger.error(f"Failed to complete backtest for {ticker}: {e}")
                all_results[ticker] = {'error': str(e)}
        
        # Generate comparison report if multiple tickers
        if len(results_dirs) > 1:
            comparison_path = Path(self.config_manager.get_results_dir()) / "comparison_report.csv"
            self.reporter.generate_comparison_report(results_dirs, str(comparison_path))
        
        logger.info(f"Completed all backtests. Results: {len(all_results)} tickers processed")
        
        return all_results

    def get_summary(self) -> str:
        """Get a formatted summary of the latest backtest results."""
        if self.reporter and self.reporter.metrics:
            return self.reporter.create_metrics_summary()
        else:
            return "No backtest results available yet."