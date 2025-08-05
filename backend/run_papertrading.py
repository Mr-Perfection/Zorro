#!/usr/bin/env python3
"""
CLI interface for real-time paper trading with Alpaca integration.

This script provides a command-line interface for executing LLM-powered trading
decisions using Alpaca's paper trading environment.
"""

import os
import sys
import argparse
import time
from pathlib import Path
from datetime import datetime, date
import logging

# Add current directory to Python path
project_root = Path(__file__).parent.absolute()
sys.path.insert(0, str(project_root))

from papertrading import PaperTradingEngine
from papertrading.exceptions import PaperTradingError, AlpacaConnectionError, ConfigurationError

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
    required_keys = ["ALPACA_API_KEY", "ALPACA_SECRET_KEY"]
    missing_keys = [key for key in required_keys if not os.getenv(key)]
    
    if missing_keys:
        print("❌ Missing required Alpaca API keys:")
        for key in missing_keys:
            print(f"   - {key}")
        print("\n📋 Please set the following environment variables:")
        for key in missing_keys:
            print(f"   export {key}=your_api_key_here")
        print("\nOr copy .env.example to .env and fill in your keys")
        print("Get your API keys from: https://app.alpaca.markets/paper/dashboard/overview")
        return False
    
    print("✅ Alpaca API keys are set")
    return True


def execute_single_trade(engine: PaperTradingEngine, ticker: str, verbose: bool = False) -> dict:
    """Execute a single trade for a ticker."""
    print(f"\n🔄 Analyzing {ticker}...")
    
    try:
        result = engine.execute_trade(ticker)
        
        if result['success']:
            print(f"✅ {result['message']}")
            if verbose:
                print(f"   Current Price: ${result['current_price']:.2f}")
                print(f"   Decision: {result['decision']}")
        else:
            print(f"❌ {result['message']}")
            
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


def run_interactive_session(engine: PaperTradingEngine):
    """Run interactive trading session."""
    print("\n🚀 Starting interactive paper trading session")
    print("Commands: trade <TICKER>, portfolio, session, quit")
    print("Example: trade NVDA")
    
    while True:
        try:
            command = input("\npapertrading> ").strip().lower()
            
            if command in ['quit', 'exit', 'q']:
                break
                
            elif command == 'portfolio':
                try:
                    summary = engine.get_portfolio_summary()
                    print(f"\n📊 Portfolio Summary:")
                    print(f"   Account Value: ${summary['account_value']:,.2f}")
                    print(f"   Buying Power: ${summary['buying_power']:,.2f}")
                    print(f"   Cash: ${summary['cash']:,.2f}")
                    print(f"   Day Trade Count: {summary['daytrade_count']}")
                    print(f"   Positions: {summary['positions_count']}")
                    
                    if summary['positions']:
                        print("\n   Current Positions:")
                        for pos in summary['positions']:
                            pnl_sign = "+" if pos['unrealized_pl'] >= 0 else ""
                            print(f"     {pos['symbol']}: {pos['qty']} shares, "
                                  f"${pos['market_value']:,.2f} value, "
                                  f"{pnl_sign}${pos['unrealized_pl']:,.2f} P&L ({pos['unrealized_plpc']:.1f}%)")
                                  
                except Exception as e:
                    print(f"❌ Error getting portfolio: {e}")
                    
            elif command == 'session':
                try:
                    summary = engine.get_session_summary()
                    print(f"\n📈 Session Summary:")
                    print(f"   Duration: {summary['session_duration_minutes']:.1f} minutes")
                    print(f"   Total Orders: {summary['total_orders']}")
                    print(f"   Successful: {summary['successful_orders']}")
                    print(f"   Failed: {summary['failed_orders']}")
                    
                    if 'llm_costs' in summary:
                        costs = summary['llm_costs']
                        print(f"   LLM Costs: ${costs.get('total_cost', 0):.4f}")
                        
                except Exception as e:
                    print(f"❌ Error getting session summary: {e}")
                    
            elif command.startswith('trade '):
                parts = command.split()
                if len(parts) == 2:
                    ticker = parts[1].upper()
                    execute_single_trade(engine, ticker, verbose=True)
                else:
                    print("Usage: trade <TICKER>")
                    
            elif command == 'help':
                print("\nAvailable commands:")
                print("  trade <TICKER>  - Execute trade for ticker")
                print("  portfolio       - Show portfolio summary")
                print("  session         - Show session summary")
                print("  help            - Show this help")
                print("  quit            - Exit session")
                
            else:
                print("Unknown command. Type 'help' for available commands.")
                
        except KeyboardInterrupt:
            print("\n\n⏹️  Session interrupted by user")
            break
        except EOFError:
            break
    
    print("\n👋 Paper trading session ended")


def run_scheduled_trading(engine: PaperTradingEngine, tickers: list, interval_minutes: int):
    """Run scheduled trading for multiple tickers."""
    print(f"\n⏰ Starting scheduled trading every {interval_minutes} minutes")
    print(f"📊 Tickers: {', '.join(tickers)}")
    print("Press Ctrl+C to stop")
    
    try:
        while True:
            print(f"\n🔄 Running scheduled analysis at {datetime.now().strftime('%H:%M:%S')}")
            
            for ticker in tickers:
                try:
                    result = execute_single_trade(engine, ticker)
                    time.sleep(1)  # Brief pause between tickers
                except Exception as e:
                    print(f"❌ Error with {ticker}: {e}")
            
            print(f"⏳ Waiting {interval_minutes} minutes until next analysis...")
            time.sleep(interval_minutes * 60)
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Scheduled trading stopped by user")


def main():
    """Main function to run paper trading CLI."""
    parser = argparse.ArgumentParser(
        description="Real-time paper trading with LLM agents and Alpaca",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --ticker NVDA                    # Single trade execution
  %(prog)s --ticker NVDA AAPL --interactive # Interactive session with tickers
  %(prog)s --ticker NVDA --interval 30      # Scheduled trading every 30 minutes
  %(prog)s --interactive                    # Interactive session without preset tickers
        """
    )
    
    # Trading arguments
    parser.add_argument(
        '--ticker', '--tickers',
        nargs='+',
        help='Stock ticker symbols to trade'
    )
    
    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Run interactive trading session'
    )
    
    parser.add_argument(
        '--interval',
        type=int,
        help='Scheduled trading interval in minutes'
    )
    
    # Configuration
    parser.add_argument(
        '--config',
        help='Path to configuration file'
    )
    
    parser.add_argument(
        '--paper',
        action='store_true',
        default=True,
        help='Use paper trading (default: True)'
    )
    
    parser.add_argument(
        '--live',
        action='store_true',
        help='Use LIVE trading (CAUTION: real money!)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if not args.ticker and not args.interactive:
        parser.error("Must specify either --ticker or --interactive")
    
    if args.interval and not args.ticker:
        parser.error("--interval requires --ticker")
        
    if args.live and args.paper:
        parser.error("Cannot use both --live and --paper")
    
    # Setup logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logging.getLogger('papertrading').setLevel(logging.DEBUG)
    
    # Warning for live trading
    if args.live:
        print("⚠️  LIVE TRADING MODE - USING REAL MONEY!")
        response = input("Are you sure you want to continue? (yes/no): ")
        if response.lower() != 'yes':
            print("Exiting...")
            sys.exit(0)
    
    paper_mode = not args.live
    mode_str = "paper" if paper_mode else "LIVE"
    print(f"🚀 Starting showmethemoney paper trading system ({mode_str} mode)")
    
    # Load environment variables
    if not load_env_file():
        print("⚠️  No .env file found - make sure API keys are set in environment")
    
    # Check API keys
    if not check_api_keys():
        sys.exit(1)
    
    try:
        # Initialize paper trading engine
        print("\n🔧 Initializing paper trading engine...")
        engine = PaperTradingEngine(args.config)
        
        # Override paper mode if specified
        if args.live:
            engine.config.update('papertrading.alpaca.paper', False)
        
        # Initialize components
        engine.initialize_components()
        
        # Show initial portfolio status
        try:
            portfolio = engine.get_portfolio_summary()
            print(f"\n💰 Initial Portfolio Status:")
            print(f"   Account Value: ${portfolio['account_value']:,.2f}")
            print(f"   Buying Power: ${portfolio['buying_power']:,.2f}")
            print(f"   Mode: {'Paper Trading' if paper_mode else 'LIVE TRADING'}")
        except Exception as e:
            print(f"⚠️  Could not get initial portfolio status: {e}")
        
        # Execute based on mode
        if args.interactive:
            run_interactive_session(engine)
            
        elif args.interval:
            run_scheduled_trading(engine, args.ticker, args.interval)
            
        else:
            # Single execution mode
            print(f"\n📊 Executing trades for: {', '.join(args.ticker)}")
            
            results = []
            for ticker in args.ticker:
                result = execute_single_trade(engine, ticker, verbose=True)
                results.append(result)
                time.sleep(1)  # Brief pause between trades
            
            # Show session summary
            try:
                summary = engine.get_session_summary()
                print(f"\n📈 Session Summary:")
                print(f"   Total Orders: {summary['total_orders']}")
                print(f"   Successful: {summary['successful_orders']}")
                print(f"   Failed: {summary['failed_orders']}")
                
                if 'llm_costs' in summary:
                    costs = summary['llm_costs']
                    print(f"   LLM Costs: ${costs.get('total_cost', 0):.4f}")
                    
            except Exception as e:
                logger.error(f"Error getting final summary: {e}")
        
        print("\n🎉 Paper trading completed successfully!")
        
    except ConfigurationError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("Check your configuration file and API keys")
        sys.exit(1)
        
    except AlpacaConnectionError as e:
        print(f"\n❌ Alpaca Connection Error: {e}")
        print("Check your API keys and network connection")
        sys.exit(1)
        
    except PaperTradingError as e:
        print(f"\n❌ Paper Trading Error: {e}")
        sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n⏹️  Paper trading interrupted by user")
        sys.exit(1)
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()