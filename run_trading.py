#!/usr/bin/env python3
"""
Main entry point for running the showmethemoney trading system.
This script provides a simple interface to run TradingAgents.
"""

import os
import sys
from pathlib import Path

# Add TradingAgents to Python path
project_root = Path(__file__).parent.absolute()
trading_agents_path = project_root / "TradingAgents"
sys.path.insert(0, str(trading_agents_path))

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
        print(f"Warning: Error loading .env file: {e}")
        return False

# Load environment variables
load_env_file()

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

def main():
    """Main function to run the trading system."""
    print("🚀 Starting showmethemoney trading system...")
    
    # Check API keys
    if not check_api_keys():
        sys.exit(1)
    
    try:
        # Import and run TradingAgents
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        from tradingagents.default_config import DEFAULT_CONFIG
        
        # Create trading agent with default config
        config = DEFAULT_CONFIG.copy()
        ta = TradingAgentsGraph(debug=True, config=config)
        
        # Example usage - you can modify this
        ticker = input("Enter ticker symbol (default: NVDA): ").strip() or "NVDA"
        date = input("Enter date (YYYY-MM-DD, default: 2024-05-10): ").strip() or "2024-05-10"
        
        print(f"\n🔍 Analyzing {ticker} for {date}...")
        print("This may take several minutes as agents gather and analyze data...\n")
        
        # Forward propagate through the trading agents
        _, decision = ta.propagate(ticker, date)
        
        print("\n" + "="*50)
        print("🎯 TRADING DECISION")
        print("="*50)
        print(decision)
        print("="*50)
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure TradingAgents is properly installed. Run: python setup.py")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error running trading system: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()