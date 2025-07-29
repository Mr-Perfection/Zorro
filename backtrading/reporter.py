"""
Reporting and visualization for backtrading system.
"""

import logging
import json
import os
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, date
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
import seaborn as sns

from .portfolio import PortfolioManager
from .cost_tracker import CostTracker

logger = logging.getLogger(__name__)

# Set matplotlib style
plt.style.use('default')
sns.set_palette("husl")


class ReportGenerator:
    """Generates comprehensive reports and visualizations for backtesting results."""

    def __init__(self, portfolio: PortfolioManager, cost_tracker: CostTracker, config: Dict[str, Any]):
        """
        Initialize report generator.
        
        Args:
            portfolio: Portfolio manager instance
            cost_tracker: Cost tracker instance
            config: Configuration dictionary
        """
        self.portfolio = portfolio
        self.cost_tracker = cost_tracker
        self.config = config
        self.metrics = {}

    def calculate_metrics(self, price_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate comprehensive performance metrics.
        
        Args:
            price_data: DataFrame with price history and dates
            
        Returns:
            Dictionary of calculated metrics
        """
        portfolio_values = pd.DataFrame(self.portfolio.daily_values, columns=['date', 'value'])
        
        if portfolio_values.empty:
            return {
                'total_return': 0.0,
                'annualized_return': 0.0,
                'sharpe_ratio': 0.0,
                'max_drawdown': 0.0,
                'win_rate': 0.0,
                'number_of_trades': 0,
                'total_llm_cost': 0.0,
                'profit_factor': 0.0,
                'avg_trade_return': 0.0
            }
        
        # Calculate returns
        portfolio_values['returns'] = portfolio_values['value'].pct_change()
        total_return = ((portfolio_values['value'].iloc[-1] - self.portfolio.starting_capital) 
                       / self.portfolio.starting_capital) * 100
        
        # Annualized return
        days = (portfolio_values['date'].iloc[-1] - portfolio_values['date'].iloc[0]).days
        if days > 0:
            annualized_return = ((portfolio_values['value'].iloc[-1] / self.portfolio.starting_capital) 
                               ** (365.25 / days) - 1) * 100
        else:
            annualized_return = 0.0
        
        # Sharpe ratio (assuming 2% risk-free rate)
        risk_free_rate = 0.02 / 252  # Daily risk-free rate
        excess_returns = portfolio_values['returns'].dropna() - risk_free_rate
        sharpe_ratio = excess_returns.mean() / excess_returns.std() * np.sqrt(252) if excess_returns.std() != 0 else 0.0
        
        # Maximum drawdown
        rolling_max = portfolio_values['value'].expanding().max()
        drawdown = (portfolio_values['value'] - rolling_max) / rolling_max
        max_drawdown = abs(drawdown.min()) * 100
        
        # Trade analysis
        trades_df = self.portfolio.get_trades_dataframe()
        number_of_trades = len(trades_df)
        
        # Win rate calculation
        win_rate = 0.0
        profit_factor = 0.0
        avg_trade_return = 0.0
        
        if not trades_df.empty:
            # Group trades by ticker to calculate per-position P&L
            trade_pnl = []
            for ticker in trades_df['ticker'].unique():
                ticker_trades = trades_df[trades_df['ticker'] == ticker].sort_values('timestamp')
                
                position = 0
                avg_cost = 0
                
                for _, trade in ticker_trades.iterrows():
                    if trade['action'] == 'BUY':
                        if position == 0:
                            avg_cost = trade['price']
                            position = trade['quantity']
                        else:
                            total_cost = (position * avg_cost) + (trade['quantity'] * trade['price'])
                            position += trade['quantity']
                            avg_cost = total_cost / position
                    
                    elif trade['action'] == 'SELL' and position > 0:
                        pnl = (trade['price'] - avg_cost) * trade['quantity'] - trade['commission'] - trade['sec_fee']
                        trade_pnl.append(pnl)
                        position -= trade['quantity']
            
            if trade_pnl:
                winning_trades = [pnl for pnl in trade_pnl if pnl > 0]
                losing_trades = [pnl for pnl in trade_pnl if pnl <= 0]
                
                win_rate = len(winning_trades) / len(trade_pnl) * 100
                avg_trade_return = np.mean(trade_pnl)
                
                if losing_trades:
                    profit_factor = abs(sum(winning_trades)) / abs(sum(losing_trades)) if losing_trades else float('inf')
        
        # LLM cost
        total_llm_cost = self.cost_tracker.get_total_cost()
        
        self.metrics = {
            'total_return': round(total_return, 2),
            'annualized_return': round(annualized_return, 2),
            'sharpe_ratio': round(sharpe_ratio, 2),
            'max_drawdown': round(max_drawdown, 2),
            'win_rate': round(win_rate, 2),
            'number_of_trades': number_of_trades,
            'total_llm_cost': round(total_llm_cost, 4),
            'profit_factor': round(profit_factor, 2),
            'avg_trade_return': round(avg_trade_return, 2),
            'starting_capital': self.portfolio.starting_capital,
            'ending_capital': portfolio_values['value'].iloc[-1] if not portfolio_values.empty else self.portfolio.starting_capital,
            'total_fees': round(trades_df['commission'].sum() + trades_df['sec_fee'].sum(), 2) if not trades_df.empty else 0.0
        }
        
        return self.metrics

    def create_performance_chart(self, price_data: pd.DataFrame, ticker: str, output_path: str) -> None:
        """
        Create comprehensive performance visualization.
        
        Args:
            price_data: DataFrame with price history
            ticker: Stock ticker symbol
            output_path: Path to save chart
        """
        try:
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
            fig.suptitle(f'{ticker} Backtrading Results', fontsize=16, fontweight='bold')
            
            # 1. Stock Price and Trade Points
            trades_df = self.portfolio.get_trades_dataframe()
            
            ax1.plot(price_data.index, price_data['Close'], label=f'{ticker} Price', linewidth=2, alpha=0.8)
            
            if not trades_df.empty:
                buy_trades = trades_df[trades_df['action'] == 'BUY']
                sell_trades = trades_df[trades_df['action'] == 'SELL']
                
                if not buy_trades.empty:
                    ax1.scatter(buy_trades['timestamp'], buy_trades['price'], 
                              color='green', marker='^', s=100, label='Buy', zorder=5)
                
                if not sell_trades.empty:
                    ax1.scatter(sell_trades['timestamp'], sell_trades['price'], 
                              color='red', marker='v', s=100, label='Sell', zorder=5)
            
            ax1.set_title('Stock Price with Trade Points')
            ax1.set_ylabel('Price ($)')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            # 2. Portfolio Value Over Time
            portfolio_values = pd.DataFrame(self.portfolio.daily_values, columns=['date', 'value'])
            if not portfolio_values.empty:
                ax2.plot(portfolio_values['date'], portfolio_values['value'], 
                        label='Portfolio Value', linewidth=2, color='blue')
                ax2.axhline(y=self.portfolio.starting_capital, color='gray', 
                           linestyle='--', alpha=0.7, label='Starting Capital')
            
            ax2.set_title('Portfolio Value Over Time')
            ax2.set_ylabel('Portfolio Value ($)')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
            
            # 3. Cumulative Returns vs Buy & Hold
            if not portfolio_values.empty and len(price_data) > 0:
                # Calculate strategy returns
                strategy_returns = ((portfolio_values['value'] - self.portfolio.starting_capital) 
                                  / self.portfolio.starting_capital) * 100
                
                # Calculate buy & hold returns
                start_price = price_data['Close'].iloc[0]
                end_price = price_data['Close'].iloc[-1]
                buy_hold_return = ((end_price - start_price) / start_price) * 100
                
                ax3.plot(portfolio_values['date'], strategy_returns, 
                        label='Strategy', linewidth=2, color='blue')
                ax3.axhline(y=buy_hold_return, color='orange', linestyle='--', 
                           label=f'Buy & Hold ({buy_hold_return:.1f}%)')
                ax3.axhline(y=0, color='gray', linestyle='-', alpha=0.5)
            
            ax3.set_title('Cumulative Returns Comparison')
            ax3.set_ylabel('Returns (%)')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
            
            # 4. LLM Cost Over Time
            usage_df = self.cost_tracker.get_usage_dataframe()
            if not usage_df.empty:
                daily_costs = usage_df.groupby(usage_df['timestamp'].dt.date)['total_cost'].sum().cumsum()
                ax4.plot(daily_costs.index, daily_costs.values, 
                        label='Cumulative LLM Cost', linewidth=2, color='red')
                ax4.fill_between(daily_costs.index, 0, daily_costs.values, alpha=0.3, color='red')
            
            ax4.set_title('LLM Cost Over Time')
            ax4.set_ylabel('Cumulative Cost ($)')
            ax4.legend()
            ax4.grid(True, alpha=0.3)
            
            # Format x-axes
            for ax in [ax1, ax2, ax3, ax4]:
                ax.tick_params(axis='x', rotation=45)
                if hasattr(ax.get_xaxis(), 'set_major_formatter'):
                    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
                    ax.xaxis.set_major_locator(mdates.MonthLocator())
            
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Performance chart saved to {output_path}")
            
        except Exception as e:
            logger.error(f"Error creating performance chart: {e}")

    def create_metrics_summary(self) -> str:
        """
        Create a formatted metrics summary.
        
        Returns:
            Formatted string with key metrics
        """
        if not self.metrics:
            return "No metrics calculated yet."
        
        summary = f"""
📊 BACKTRADING PERFORMANCE SUMMARY
{'='*50}

💰 Financial Performance:
   Total Return: {self.metrics['total_return']:.2f}%
   Annualized Return: {self.metrics['annualized_return']:.2f}%
   Starting Capital: ${self.metrics['starting_capital']:,.2f}
   Ending Capital: ${self.metrics['ending_capital']:,.2f}

📈 Risk Metrics:
   Sharpe Ratio: {self.metrics['sharpe_ratio']:.2f}
   Maximum Drawdown: {self.metrics['max_drawdown']:.2f}%

🎯 Trading Statistics:
   Number of Trades: {self.metrics['number_of_trades']}
   Win Rate: {self.metrics['win_rate']:.2f}%
   Average Trade Return: ${self.metrics['avg_trade_return']:.2f}
   Profit Factor: {self.metrics['profit_factor']:.2f}

💸 Costs:
   Total Trading Fees: ${self.metrics['total_fees']:.2f}
   Total LLM Costs: ${self.metrics['total_llm_cost']:.4f}

{'='*50}
"""
        return summary

    def save_results(self, ticker: str, start_date: str, end_date: str, 
                    price_data: pd.DataFrame, agent_reports: Dict[str, Any]) -> str:
        """
        Save comprehensive backtrading results.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date string
            end_date: End date string  
            price_data: Price data DataFrame
            agent_reports: Dictionary of agent reports
            
        Returns:
            Path to results directory
        """
        # Create results directory
        results_dir = Path(self.config.get('output', {}).get('results_dir', 'results'))
        ticker_dir = results_dir / ticker / f"{start_date}_to_{end_date}"
        ticker_dir.mkdir(parents=True, exist_ok=True)
        
        # Calculate metrics
        self.calculate_metrics(price_data)
        
        # Save configuration
        config_path = ticker_dir / "configs.json"
        with open(config_path, 'w') as f:
            json.dump(self.config, f, indent=2, default=str)
        
        # Save metrics
        metrics_path = ticker_dir / "metrics.json"
        with open(metrics_path, 'w') as f:
            json.dump(self.metrics, f, indent=2)
        
        # Save trades
        trades_path = ticker_dir / "trades.csv"
        trades_df = self.portfolio.get_trades_dataframe()
        if not trades_df.empty:
            trades_df.to_csv(trades_path, index=False)
        
        # Save LLM costs
        llm_costs_path = ticker_dir / "llm_costs.csv"
        self.cost_tracker.save_usage_log(str(llm_costs_path))
        
        # Save agent reports
        if agent_reports:
            # Save consolidated state log
            state_log_path = ticker_dir / f"full_states_log_{start_date}_to_{end_date}.json"
            with open(state_log_path, 'w') as f:
                json.dump(agent_reports, f, indent=2, default=str)
            
            # Save individual reports as markdown
            for report_type, content in agent_reports.items():
                if isinstance(content, str) and content.strip():
                    report_path = ticker_dir / f"{report_type}.md"
                    with open(report_path, 'w') as f:
                        f.write(f"# {report_type.replace('_', ' ').title()}\n\n")
                        f.write(content)
        
        # Create performance chart
        chart_path = ticker_dir / "chart.png"
        self.create_performance_chart(price_data, ticker, str(chart_path))
        
        # Save summary report
        summary_path = ticker_dir / "summary.txt"
        with open(summary_path, 'w') as f:
            f.write(self.create_metrics_summary())
            f.write("\n\nPortfolio Summary:\n")
            f.write(json.dumps(self.portfolio.get_portfolio_summary(), indent=2))
        
        logger.info(f"Results saved to {ticker_dir}")
        return str(ticker_dir)

    def generate_comparison_report(self, results_dirs: List[str], output_path: str) -> None:
        """
        Generate comparison report across multiple backtests.
        
        Args:
            results_dirs: List of results directory paths
            output_path: Path to save comparison report
        """
        try:
            comparison_data = []
            
            for results_dir in results_dirs:
                metrics_path = Path(results_dir) / "metrics.json"
                if metrics_path.exists():
                    with open(metrics_path, 'r') as f:
                        metrics = json.load(f)
                    
                    # Extract ticker and date range from path
                    path_parts = Path(results_dir).parts
                    ticker = path_parts[-2] if len(path_parts) >= 2 else "Unknown"
                    date_range = path_parts[-1] if len(path_parts) >= 1 else "Unknown"
                    
                    metrics['ticker'] = ticker
                    metrics['date_range'] = date_range
                    comparison_data.append(metrics)
            
            if comparison_data:
                comparison_df = pd.DataFrame(comparison_data)
                comparison_df.to_csv(output_path, index=False)
                logger.info(f"Comparison report saved to {output_path}")
            else:
                logger.warning("No valid results found for comparison")
                
        except Exception as e:
            logger.error(f"Error generating comparison report: {e}")

    def create_trade_log(self) -> pd.DataFrame:
        """Create detailed trade log with additional analysis."""
        trades_df = self.portfolio.get_trades_dataframe()
        
        if trades_df.empty:
            return trades_df
        
        # Add additional calculated fields
        trades_df['trade_value'] = trades_df['quantity'] * trades_df['price']
        trades_df['total_fees'] = trades_df['commission'] + trades_df['sec_fee']
        trades_df['fee_percentage'] = (trades_df['total_fees'] / trades_df['trade_value']) * 100
        
        return trades_df