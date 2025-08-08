# Codebase Structure

## Root Directory Structure
```
showmethemoney/
├── backend/                    # Main project directory
│   ├── TradingAgents/         # Git submodule (private repository)
│   ├── papertrading/          # Real-time paper trading module
│   ├── backtrading/           # Backtesting and simulation module
│   ├── tests/                 # Unit tests
│   ├── eval_results/          # Trading evaluation results
│   ├── pyproject.toml         # UV project configuration
│   ├── setup.py              # Project initialization script
│   ├── .env.example           # Environment configuration template
│   ├── CLAUDE.md              # Claude Code development guidelines
│   └── README.md              # Project documentation
```

## Core Modules

### TradingAgents Submodule (External)
- **Location**: `backend/TradingAgents/`
- **Purpose**: Core multi-agent trading framework
- **Key Files**:
  - `tradingagents/graph/trading_graph.py`: Main orchestration graph
  - `tradingagents/agents/`: Individual agent implementations
  - `tradingagents/dataflows/`: Data fetching utilities
  - `tradingagents/default_config.py`: System configuration
  - `cli/main.py`: Interactive CLI interface

### Paper Trading Module
- **Location**: `backend/papertrading/`
- **Purpose**: Real-time trading with Alpaca API
- **Key Files**:
  - `engine.py`: Main paper trading engine
  - `alpaca_client.py`: Alpaca API integration
  - `config.py`: Paper trading configuration
  - `exceptions.py`: Custom exception classes

### Backtesting Module
- **Location**: `backend/backtrading/`
- **Purpose**: Historical simulation and analysis
- **Key Files**:
  - `engine.py`: Backtesting engine
  - `portfolio.py`: Portfolio management
  - `executor.py`: Trade execution simulation
  - `reporter.py`: Performance reporting
  - `cost_tracker.py`: Trading cost analysis

### Entry Points
- `run_trading.py`: Simple programmatic interface
- `run_papertrading.py`: Paper trading execution
- `run_backtrading.py`: Backtesting execution

### Configuration Files
- `pyproject.toml`: UV project dependencies and workspace configuration
- `backtest_config.yaml`: Backtesting parameters
- `papertrading/papertrading_config.yaml`: Paper trading settings
- `.env.example`: Environment variable template

### Testing Structure
- `tests/`: Unit tests directory
- `tests/test_papertrading_engine.py`: Comprehensive paper trading tests
- Uses pytest framework with mock objects for API testing

### Results and Logging
- `eval_results/`: Trading evaluation outputs
- Agent outputs logged to `results/{ticker}/{date}/message_tool.log`
- Reports saved as markdown files in `results/{ticker}/{date}/reports/`