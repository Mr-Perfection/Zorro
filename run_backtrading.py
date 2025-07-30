#!/usr/bin/env python3
"""
Main entry point for running backtrading simulations.

This script provides a comprehensive backtesting system for LLM-powered trading decisions
with paper trading simulation, portfolio management, and detailed reporting.
"""

import os
import sys
import argparse
from pathlib import Path
from datetime import datetime, date, timedelta
import logging

# Add current directory to Python path
project_root = Path(__file__).parent.absolute()
sys.path.insert(0, str(project_root))

from backtrading import BacktradingEngine
from backtrading.config import ConfigManager

# Setup basic logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_env_file():
    """Load environment variables from .env file."""
    env_file = project_root / ".env"
    if not env_file.exists():
        return False
    
    try:
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    if value and not value.startswith('your_'):
                        os.environ[key] = value
        return True
    except Exception as e:
        logger.warning(f"Error loading .env file: {e}")
        return False


def check_api_keys():
    """Check if required API keys are set."""
    required_keys = ["FINNHUB_API_KEY", "OPENAI_API_KEY"]
    missing_keys = [key for key in required_keys if not os.getenv(key)]
    
    if missing_keys:
        print("❌ Missing required API keys:")
        for key in missing_keys:
            print(f"   - {key}")
        print("\n📋 Please set the following environment variables:")
        for key in missing_keys:
            print(f"   export {key}=your_api_key_here")
        print("\nOr copy .env.example to .env and fill in your keys")
        return False
    
    print("✅ All required API keys are set")
    return True


def validate_date(date_string):
    """Validate date format."""
    try:
        return datetime.strptime(date_string, '%Y-%m-%d').date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid date format: {date_string}. Use YYYY-MM-DD")


def main():
    """Main function to run backtesting."""
    parser = argparse.ArgumentParser(
        description="Run LLM-powered trading backtests",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s NVDA --start 2024-01-01 --end 2024-12-31
  %(prog)s NVDA AAPL MSFT --start 2024-06-01 --end 2024-09-01 --config custom_config.yaml
  %(prog)s SPY --start 2024-01-01 --end 2024-03-31 --refresh
        """
    )
    
    # Positional arguments
    parser.add_argument(
        'tickers',
        nargs='+',
        help='Stock ticker symbols to backtest (e.g., NVDA AAPL MSFT)'
    )
    
    # Date arguments
    parser.add_argument(
        '--start', '--start-date',
        type=validate_date,
        required=True,
        help='Start date for backtesting (YYYY-MM-DD)'
    )
    
    parser.add_argument(
        '--end', '--end-date',
        type=validate_date,
        required=True,
        help='End date for backtesting (YYYY-MM-DD)'
    )
    
    # Configuration
    parser.add_argument(
        '--config',
        default='backtest_config.yaml',
        help='Path to configuration file (default: backtest_config.yaml)'
    )
    
    parser.add_argument(
        '--refresh',
        action='store_true',
        help='Force refresh of price data (ignore cached data)'
    )
    
    # Output options
    parser.add_argument(
        '--output-dir',
        help='Override output directory for results'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without executing'
    )
    
    args = parser.parse_args()
    
    # Validate dates
    if args.start >= args.end:
        parser.error("Start date must be before end date")
    
    if args.start > date.today():
        parser.error("Start date cannot be in the future")
    
    # Setup logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logging.getLogger('backtrading').setLevel(logging.DEBUG)
    
    print("🚀 Starting showmethemoney backtrading system...")
    print(f"📊 Backtesting {', '.join(args.tickers)} from {args.start} to {args.end}")
    
    # Load environment variables
    if not load_env_file():
        print("⚠️  No .env file found - make sure API keys are set in environment")
    
    # Check API keys
    if not check_api_keys():
        sys.exit(1)
    
    # Check configuration file
    if not os.path.exists(args.config):
        print(f"❌ Configuration file not found: {args.config}")
        print("📋 Creating default configuration file...")
        
        # Create default config if it doesn't exist
        try:
            config_manager = ConfigManager(args.config)
        except FileNotFoundError:
            # Copy default config
            default_config_path = project_root / "backtest_config.yaml"
            if default_config_path.exists():
                import shutil
                shutil.copy(default_config_path, args.config)
                print(f"✅ Created default configuration: {args.config}")
            else:
                print(f"❌ Could not create default configuration")
                sys.exit(1)
    
    try:
        # Initialize configuration manager and update settings
        config_manager = ConfigManager(args.config)
        
        # Update configuration with command line arguments
        config_manager.update_time_range(
            args.start.strftime('%Y-%m-%d'),
            args.end.strftime('%Y-%m-%d')
        )
        config_manager.update_tickers(args.tickers)
        
        if args.output_dir:
            config_manager.set('output.results_dir', args.output_dir)
        
        if args.refresh:
            config_manager.set('data.refresh_data', True)
        
        # Show configuration summary
        print("\n📋 Configuration Summary:")
        print(f"   Starting Capital: ${config_manager.get_starting_capital():,.2f}")
        print(f"   Position Size: {config_manager.get_position_size_pct()*100:.1f}% per position")
        print(f"   Trading Frequency: {config_manager.get_trading_frequency()}")
        print(f"   Results Directory: {config_manager.get_results_dir()}")
        print(f"   Refresh Data: {args.refresh}")
        
        if args.dry_run:
            print("\n🔍 DRY RUN - No actual backtesting will be performed")
            print(f"Would backtest: {', '.join(args.tickers)}")
            print(f"Date range: {args.start} to {args.end}")
            print(f"Configuration: {args.config}")
            return
        
        # Initialize and run backtesting engine
        print("\n🔧 Initializing backtesting engine...")
        engine = BacktradingEngine(args.config)
        
        print("📈 Starting backtest execution...")
        print("This may take several minutes as agents analyze market data...\n")
        
        # Run backtests
        if len(args.tickers) == 1:
            # Single ticker backtest
            ticker = args.tickers[0]
            results = engine.execute_backtest(
                ticker,
                args.start.strftime('%Y-%m-%d'),
                args.end.strftime('%Y-%m-%d'),
                args.refresh
            )
            
            print("\n" + "="*60)
            print("🎯 BACKTEST RESULTS")
            print("="*60)
            print(engine.get_summary())
            print(f"\n📁 Detailed results saved to: {results['results_dir']}")
            
        else:
            # Multiple ticker backtests
            results = engine.run_multiple_backtests(
                args.tickers,
                args.start.strftime('%Y-%m-%d'),
                args.end.strftime('%Y-%m-%d'),
                args.refresh
            )
            
            print("\n" + "="*60)
            print("🎯 BACKTEST RESULTS SUMMARY")
            print("="*60)
            
            for ticker, result in results.items():
                if 'error' in result:
                    print(f"\n❌ {ticker}: FAILED - {result['error']}")
                else:
                    metrics = result.get('metrics', {})
                    total_return = metrics.get('total_return', 0)
                    sharpe = metrics.get('sharpe_ratio', 0)
                    max_dd = metrics.get('max_drawdown', 0)
                    
                    print(f"\n✅ {ticker}:")
                    print(f"   Total Return: {total_return:.2f}%")
                    print(f"   Sharpe Ratio: {sharpe:.2f}")
                    print(f"   Max Drawdown: {max_dd:.2f}%")
                    print(f"   Results: {result['results_dir']}")
            
            # Show comparison report location if available
            comparison_path = Path(config_manager.get_results_dir()) / "comparison_report.csv"
            if comparison_path.exists():
                print(f"\n📊 Comparison report: {comparison_path}")
        
        print("\n🎉 Backtest completed successfully!")
        
    except KeyboardInterrupt:
        print("\n⏹️  Backtest interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error during backtesting: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        print(f"\n❌ Backtest failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()