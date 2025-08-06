# Suggested Commands for Development

## Essential Setup Commands

### Initial Project Setup
```bash
# Clone with TradingAgents submodule
git clone --recursive https://github.com/your-username/showmethemoney.git
cd showmethemoney/backend

# Initialize project and install dependencies
python setup.py
```

### Environment Configuration
```bash
# Copy environment template and configure API keys
cp .env.example .env
# Edit .env with your API keys (FINNHUB_API_KEY, OPENAI_API_KEY)
```

## Primary Development Commands

### Running the Trading System
```bash
# Interactive CLI with rich UI (recommended)
uv run python -m TradingAgents.cli.main

# Simple programmatic interface
uv run python run_trading.py

# Direct usage
uv run python TradingAgents/main.py

# Paper trading
uv run python run_papertrading.py

# Backtesting
uv run python run_backtrading.py
```

### Apple Silicon (M1/M2/M3) Users
```bash
# If running under Rosetta emulation, use architecture prefix
arch -x86_64 python run_trading.py
```

## Code Quality and Testing

### Linting and Formatting
```bash
# Format code with Black
uv run black .

# Lint code with Flake8
uv run flake8 .

# Type checking with MyPy
uv run mypy .
```

### Testing
```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_papertrading_engine.py

# Run tests with verbose output
uv run pytest -v

# Run tests with coverage
uv run pytest --cov
```

## Dependency Management (UV)

### Managing Dependencies
```bash
# Add new dependency
uv add <package>

# Add development dependency
uv add --dev <package>

# Sync all dependencies
uv sync

# Sync including dev dependencies
uv sync --extra dev

# Update dependencies
uv lock --upgrade

# Remove dependency
uv remove <package>
```

### Virtual Environment
```bash
# UV automatically manages virtual environments
# But you can explicitly activate if needed
source .venv/bin/activate  # On macOS/Linux
```

## Git and Version Control

### Submodule Management
```bash
# Update TradingAgents submodule
git submodule update --init --recursive

# Pull latest changes in submodule
cd TradingAgents
git pull origin main
cd ..
git add TradingAgents
git commit -m "Update TradingAgents submodule"
```

### Standard Git Commands
```bash
# Check status
git status

# Add changes
git add .

# Commit changes
git commit -m "Description of changes"

# Push changes
git push origin main
```

## System Commands (macOS/Darwin)

### File Operations
```bash
# List files and directories
ls -la

# Change directory
cd path/to/directory

# Find files
find . -name "*.py" -type f

# Search in files
grep -r "search_term" .

# Better search with ripgrep (if installed)
rg "search_term"
```

### Process Management
```bash
# Check running Python processes
ps aux | grep python

# Kill process by PID
kill <process_id>

# Monitor system resources
top
```

## Project-Specific Utilities

### Check API Configuration
```bash
# Verify API keys are configured
python -c "
import os
from pathlib import Path
from run_trading import load_env_file, check_api_keys
load_env_file()
check_api_keys()
"
```

### View Trading Results
```bash
# Navigate to results directory
ls -la results/

# View latest trading logs
tail -f results/NVDA/2024-05-10/message_tool.log

# View generated reports
ls results/NVDA/2024-05-10/reports/
```

### Debug and Troubleshooting
```bash
# Run with debug output
python run_trading.py --debug

# Check Python version
python --version

# Check UV version
uv --version

# Verify TradingAgents installation
python -c "import tradingagents; print('TradingAgents installed successfully')"
```

## Development Workflow Commands

### Before Starting Work
1. `git pull origin main` - Get latest changes
2. `uv sync --extra dev` - Ensure dependencies are up to date
3. `python setup.py` - Verify TradingAgents submodule is current

### After Completing Work
1. `uv run black .` - Format code
2. `uv run flake8 .` - Check linting
3. `uv run mypy .` - Type checking
4. `uv run pytest` - Run tests
5. `git add .` and `git commit -m "Description"` - Commit changes