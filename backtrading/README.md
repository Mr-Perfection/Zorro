# Backtrading System

A comprehensive backtesting framework for evaluating LLM-powered trading strategies with realistic paper trading simulation, portfolio management, and detailed reporting capabilities.

## 🎯 Overview

The Backtrading system enables you to test your AI trading agents against historical market data to evaluate their performance before risking real capital. It provides a complete simulation environment that includes:

- **Realistic trading conditions** with Interactive Brokers fee structure
- **Portfolio management** with position tracking and P&L calculation
- **LLM cost tracking** to understand the economics of AI-driven trading
- **Comprehensive reporting** with performance metrics and visualizations

## 🏗️ System Architecture

### Core Components

```
┌─────────────────────────────────────────────────────────────────┐
│                        Backtrading Engine                      │
│  Orchestrates the entire backtesting process and workflow      │
└─────────────────────┬───────────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
        ▼             ▼             ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ Config      │ │ Portfolio   │ │ Trading     │
│ Manager     │ │ Manager     │ │ Executor    │
│             │ │             │ │             │
│ • Settings  │ │ • Positions │ │ • Decision  │
│ • Risk Mgmt │ │ • Cash      │ │   Parsing   │
│ • Fees      │ │ • P&L       │ │ • Trade     │
│             │ │ • Trades    │ │   Execution │
└─────────────┘ └─────────────┘ └─────────────┘
        │             │             │
        └─────────────┼─────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
        ▼             ▼             ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ Cost        │ │ Report      │ │ Trading     │
│ Tracker     │ │ Generator   │ │ Agents      │
│             │ │             │ │ (LLM)       │
│ • LLM Usage │ │ • Metrics   │ │             │
│ • Token     │ │ • Charts    │ │ • Analysis  │
│   Costs     │ │ • Summary   │ │ • Decisions │
│             │ │ • Reports   │ │ • Reports   │
└─────────────┘ └─────────────┘ └─────────────┘
```

## 🔄 Backtrading Workflow

The backtrading process follows a systematic daily trading simulation:

```
Start Backtest
      │
      ▼
┌─────────────────┐
│ 1. Initialize   │ ◄─── Load configuration
│    Components   │      Set starting capital
└─────────────────┘      Configure fees
      │
      ▼
┌─────────────────┐
│ 2. Fetch Price  │ ◄─── Get historical data
│    Data         │      Cache for performance
└─────────────────┘      Validate date range
      │
      ▼
┌─────────────────┐
│ 3. Generate     │ ◄─── Daily/Weekly/Custom
│    Trading      │      Skip weekends
│    Dates        │      Filter by market hours
└─────────────────┘
      │
      ▼
┌─────────────────┐ ◄─────────────────────────────┐
│ 4. For Each     │                               │
│    Trading Day: │                               │
└─────────────────┘                               │
      │                                           │
      ▼                                           │
┌─────────────────┐                               │
│ 4a. Update      │ ◄─── Current market prices    │
│     Prices      │      Portfolio valuation     │
└─────────────────┘                               │
      │                                           │
      ▼                                           │
┌─────────────────┐                               │
│ 4b. Run LLM     │ ◄─── Technical analysis       │
│     Analysis    │      Fundamental research     │
│                 │      News sentiment           │
│                 │      Risk assessment          │
└─────────────────┘                               │
      │                                           │
      ▼                                           │
┌─────────────────┐                               │
│ 4c. Parse       │ ◄─── Extract BUY/SELL/HOLD    │
│     Decision    │      Parse confidence level   │
│                 │      Extract position size    │
└─────────────────┘                               │
      │                                           │
      ▼                                           │
┌─────────────────┐                               │
│ 4d. Execute     │ ◄─── Validate decision        │
│     Trade       │      Calculate fees           │
│                 │      Update portfolio         │
│                 │      Record transaction       │
└─────────────────┘                               │
      │                                           │
      ▼                                           │
┌─────────────────┐                               │
│ 4e. Track       │ ◄─── Record portfolio value   │
│     Performance │      Track LLM costs          │
│                 │      Log trade details        │
└─────────────────┘                               │
      │                                           │
      ▼                                           │
┌─────────────────┐                               │
│ 4f. Next Day?   │───────── Yes ─────────────────┘
└─────────────────┘
      │ No
      ▼
┌─────────────────┐
│ 5. Generate     │ ◄─── Calculate metrics
│    Reports      │      Create visualizations  
│                 │      Export trade logs
│                 │      Save agent reports
└─────────────────┘
      │
      ▼
   End Backtest
```

## 📊 Data Flow Diagram

```
Market Data (yfinance)
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│  Price Data     │────▶│  Trading Dates  │
│  • OHLCV        │     │  • Daily        │
│  • Adjustments  │     │  • Weekly       │
│  • Splits       │     │  • Custom       │
└─────────────────┘     └─────────────────┘
         │                       │
         ▼                       ▼
┌─────────────────┐     ┌─────────────────┐
│  LLM Agents     │◄────│  Current Price  │
│  • Analysts     │     │  • Close Price  │
│  • Researchers  │     │  • Volume       │
│  • Risk Mgmt    │     │  • Volatility   │
│  • Trader       │     └─────────────────┘
└─────────────────┘              
         │                       
         ▼                       
┌─────────────────┐     ┌─────────────────┐
│  Decision Text  │────▶│  Trading        │
│  • BUY/SELL     │     │  Executor       │
│  • Confidence   │     │  • Parse        │
│  • Reasoning    │     │  • Validate     │
└─────────────────┘     │  • Execute      │
                        └─────────────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  Portfolio      │
                        │  • Positions    │
                        │  • Cash         │
                        │  • P&L          │
                        │  • Trade Log    │
                        └─────────────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  Reports        │
                        │  • Metrics      │
                        │  • Charts       │
                        │  • CSV Export   │
                        │  • Summary      │
                        └─────────────────┘
```

## 🧠 LLM Agent Integration

The system integrates with TradingAgents, a sophisticated multi-agent LLM framework:

### Agent Types and Roles

```
┌─────────────────────────────────────────────────────────────────┐
│                        Trading Agents Graph                     │
└─────────────────────────────────────────────────────────────────┘
                                  │
                    ┌─────────────┼─────────────┐
                    │             │             │
                    ▼             ▼             ▼
          ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
          │ Analysts    │ │ Researchers │ │ Risk Mgmt   │
          │             │ │             │ │             │
          │ • Technical │ │ • Bull Case │ │ • Aggressive│
          │ • News      │ │ • Bear Case │ │ • Neutral   │
          │ • Social    │ │ • Market    │ │ • Conserv.  │
          │ • Fundmtl   │ │   Research  │ │             │
          └─────────────┘ └─────────────┘ └─────────────┘
                    │             │             │
                    └─────────────┼─────────────┘
                                  │
                                  ▼
                          ┌─────────────┐
                          │ Final       │
                          │ Trader      │
                          │             │
                          │ • Synthesis │
                          │ • Decision  │
                          │ • Reasoning │
                          └─────────────┘
```

### Decision Processing Flow

```
Raw LLM Output
      │
      ▼
┌─────────────────┐
│ Decision Parser │ ◄─── Regex patterns
│                 │      Action extraction
│ • Extract Action│      Confidence parsing
│ • Parse Confidence      Position sizing
│ • Get Position Size
│ • Extract Reasoning
└─────────────────┘
      │
      ▼
┌─────────────────┐
│ Decision        │ ◄─── Validation rules
│ Validator       │      Risk checks
│                 │      Portfolio limits
│ • Valid Action? │      Cash availability
│ • Sufficient Cash?
│ • Position Exists?
│ • Risk Acceptable?
└─────────────────┘
      │
      ▼
┌─────────────────┐
│ Trade Executor  │ ◄─── Portfolio state
│                 │      Current prices
│ • Calculate Qty │      Fee structure
│ • Apply Fees    │
│ • Update Portfolio
│ • Record Trade
└─────────────────┘
```

## 💰 Portfolio Management

### Position Tracking

```
Portfolio State
      │
      ├─── Cash Balance
      │    • Starting Capital: $10,000
      │    • Available Cash: Dynamic
      │    • Reserved Cash: 5% minimum
      │
      ├─── Positions
      │    • Ticker Symbol
      │    • Quantity Held
      │    • Average Cost Basis
      │    • Current Market Value
      │    • Unrealized P&L
      │
      └─── Trade History
           • Timestamp
           • Action (BUY/SELL)
           • Quantity
           • Price
           • Fees (Commission + SEC)
           • Net Amount
```

### Fee Structure (Interactive Brokers)

- **Commission**: $0.005 per share, $1.00 minimum per order
- **SEC Fee**: 0.00278% of trade value (sells only)
- **No account maintenance fees in simulation**

### Risk Management

- **Position Sizing**: Default 10% of portfolio per position
- **Cash Reserve**: Minimum 5% cash maintained
- **Maximum Positions**: Configurable limit (default 10)
- **Stop Loss/Take Profit**: Agent-driven or override available

## 📈 Performance Metrics

The system calculates comprehensive performance metrics:

### Core Metrics
- **Total Return**: Overall portfolio performance
- **Annualized Return**: Yearly equivalent return
- **Sharpe Ratio**: Risk-adjusted returns
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Win Rate**: Percentage of profitable trades
- **Number of Trades**: Trading frequency
- **Total LLM Cost**: Cost of AI decision-making

### Additional Analysis
- **Daily Portfolio Values**: Time series of portfolio worth
- **Trade-by-Trade P&L**: Individual trade performance
- **Position Duration**: Holding period analysis
- **Sector Allocation**: If trading multiple stocks

## 📊 Reporting and Visualization

### Generated Reports

```
results/
├── {TICKER}/
│   └── {START_DATE}_to_{END_DATE}/
│       ├── chart.png              # Portfolio performance chart
│       ├── configs.json           # Configuration used
│       ├── full_states_log_*.json # Complete agent reports
│       ├── llm_costs.csv         # LLM usage and costs
│       ├── metrics.json          # Performance metrics
│       ├── summary.txt           # Human-readable summary
│       └── trades.csv            # Complete trade log
└── comparison_report.csv         # Multi-ticker comparison
```

### Chart Visualizations
- **Portfolio Value Over Time**: Daily portfolio worth
- **Cumulative Returns**: Performance vs buy-and-hold
- **Drawdown Analysis**: Risk visualization
- **Trade Distribution**: Win/loss patterns

## ⚙️ Configuration

### Main Configuration File: `backtest_config.yaml`

```yaml
portfolio:
  starting_capital: 10000.0    # USD
  position_size_pct: 0.10      # 10% per position
  max_positions: 10            # Concurrent positions
  cash_reserve: 0.05           # 5% minimum cash

trading:
  frequency: "daily"           # daily/weekly/custom
  risk_management:
    use_agent_decisions: true  # Let AI decide risk params

fees:
  stock_commission_per_share: 0.005  # $0.005 per share
  minimum_commission: 1.00           # $1.00 minimum
  sec_fee_rate: 0.0000278           # SEC fee rate

reporting:
  save_charts: true            # Generate visualizations
  save_individual_reports: true # Save agent reports
  metrics:                     # Metrics to calculate
    - "total_return"
    - "sharpe_ratio"
    - "max_drawdown"
```

## 🚀 Usage Examples

### Basic Single Stock Backtest

```python
from backtrading import BacktradingEngine

# Initialize engine
engine = BacktradingEngine("backtest_config.yaml")

# Run backtest
results = engine.execute_backtest(
    ticker="NVDA",
    start_date="2024-01-01", 
    end_date="2024-03-29"
)

print(f"Total Return: {results['portfolio_summary']['total_return_pct']:.2f}%")
```

### Multiple Stock Comparison

```python
# Test multiple tickers
results = engine.run_multiple_backtests(
    tickers=["NVDA", "AAPL", "MSFT"],
    start_date="2024-01-01",
    end_date="2024-03-29"
)

# Results include comparison report
```

### Custom Configuration

```python
# Override default settings
custom_config = {
    'portfolio': {
        'starting_capital': 50000.0,
        'position_size_pct': 0.20  # 20% positions
    },
    'trading': {
        'frequency': 'weekly'  # Weekly trading
    }
}

engine = BacktradingEngine()
engine.config_manager.update_config(custom_config)
```

## 🔧 Technical Implementation

### Key Classes

1. **BacktradingEngine**: Main orchestrator
   - Coordinates all components
   - Manages data flow
   - Handles error recovery

2. **PortfolioManager**: Portfolio state management
   - Position tracking
   - Cash management
   - P&L calculation
   - Fee processing

3. **TradingExecutor**: Decision execution
   - LLM text parsing
   - Trade validation
   - Position sizing
   - Risk checks

4. **CostTracker**: LLM usage monitoring
   - Token estimation
   - Cost calculation
   - Usage analytics

5. **ReportGenerator**: Results generation
   - Metric calculation
   - Chart creation
   - Report formatting

### Error Handling

- **Graceful degradation** for missing data
- **Comprehensive logging** for debugging
- **Validation checks** at each step
- **Rollback capability** for failed trades

### Performance Optimizations

- **Data caching** for repeated backtests
- **Batch processing** where possible
- **Memory management** for large datasets
- **Configurable logging** levels

## 🔍 Troubleshooting

### Common Issues

1. **No price data found**
   - Check ticker symbol validity
   - Verify date range includes trading days
   - Ensure yfinance connectivity

2. **Agent decisions not parsing**
   - Review decision text format
   - Check regex patterns in executor
   - Enable debug logging

3. **Insufficient funds errors**
   - Verify starting capital configuration
   - Check position sizing percentages
   - Review fee calculations

4. **Performance issues**
   - Enable data caching
   - Reduce date ranges for testing
   - Check memory usage

### Debug Configuration

```yaml
logging:
  level: "DEBUG"              # Enable detailed logging
  log_to_file: true
  log_filename: "debug.log"

data:
  use_cached: true            # Speed up repeated runs
  refresh_data: false
```

## 🔮 Future Enhancements

- **Real-time data integration** for paper trading
- **Options trading support** 
- **Multiple broker fee structures**
- **Machine learning performance prediction**
- **Advanced risk management rules**
- **Multi-timeframe analysis**
- **Benchmark comparison tools**
- **Portfolio optimization suggestions**

## 📄 License

Part of the ShowMeTheMoney trading framework. See main project license for details.