# Task Completion Workflow

## Standard Task Completion Checklist

When completing any development task in the showmethemoney project, follow this validation sequence:

### 1. Code Quality Validation
```bash
# Format code with Black (required)
uv run black .

# Check linting with Flake8 (required)
uv run flake8 .

# Type checking with MyPy (required)
uv run mypy .
```

### 2. Testing Validation
```bash
# Run all tests (required)
uv run pytest

# Run specific tests if you modified specific modules
uv run pytest tests/test_papertrading_engine.py

# For new features, ensure test coverage
uv run pytest --cov
```

### 3. Functional Validation
```bash
# Test basic functionality (choose appropriate)
uv run python run_trading.py        # For trading system changes
uv run python run_papertrading.py   # For paper trading changes  
uv run python run_backtrading.py    # For backtesting changes

# Test CLI interface if modified
uv run python -m TradingAgents.cli.main
```

### 4. Environment and Dependencies
```bash
# Ensure dependencies are properly synced
uv sync --extra dev

# If you added new dependencies, verify they're in pyproject.toml
cat pyproject.toml | grep -A 10 "dependencies"
```

### 5. Documentation Updates
- Update docstrings for any new functions/classes
- Update README.md if functionality changed
- Update CLAUDE.md if development workflow changed
- Add comments for complex logic

### 6. Configuration Validation
```bash
# Verify environment configuration still works
python -c "
from run_trading import load_env_file, check_api_keys
load_env_file()
print('Environment loaded successfully')
"

# Check that setup script still works
python setup.py
```

## Specific Task Types

### When Modifying TradingAgents Integration
1. Verify submodule is up to date: `git submodule status`
2. Test all three entry points: `run_trading.py`, CLI, and direct usage
3. Check that configuration loading still works
4. Verify results are saved to correct directories

### When Modifying Paper Trading
1. Run paper trading tests: `uv run pytest tests/test_papertrading_engine.py -v`
2. Test with mock Alpaca connection
3. Verify configuration loading from `papertrading_config.yaml`
4. Check error handling for API failures

### When Modifying Backtesting
1. Test backtesting engine with sample data
2. Verify report generation works
3. Check portfolio management calculations
4. Validate cost tracking accuracy

### When Adding New Dependencies
1. Add to pyproject.toml using `uv add package_name`
2. Update requirements documentation if needed
3. Test that `python setup.py` still works
4. Verify new dependency doesn't conflict with existing ones

### When Modifying Entry Points
1. Test all entry points work: `run_trading.py`, `run_papertrading.py`, `run_backtrading.py`
2. Verify CLI still functions: `uv run python -m TradingAgents.cli.main`
3. Check error handling for missing API keys
4. Test with Apple Silicon architecture if applicable

## Pre-Commit Validation Script
Create and run this validation script before committing:

```bash
#!/bin/bash
echo "🧹 Running code formatting..."
uv run black . || exit 1

echo "🔍 Running linting..."
uv run flake8 . || exit 1

echo "🔍 Running type checking..."
uv run mypy . || exit 1

echo "🧪 Running tests..."
uv run pytest || exit 1

echo "✅ All validations passed! Safe to commit."
```

## Error Resolution Guidelines

### Common Issues and Solutions

#### Import Errors
- Ensure TradingAgents submodule is initialized: `git submodule update --init --recursive`
- Verify UV environment: `uv sync --extra dev`
- Check Python path in complex imports

#### Test Failures
- Update test fixtures if you changed function signatures
- Check mock objects match actual API responses
- Verify test data is still valid

#### Linting Errors
- Run `uv run black .` to auto-fix formatting
- Address specific flake8 warnings individually
- Update type hints for mypy errors

#### API Connection Issues
- Verify `.env` file has correct API keys
- Check that API keys are not placeholder values
- Test network connectivity to external APIs

## Post-Completion Documentation

After completing a task:

1. **Update CLAUDE.md** if you changed development workflows
2. **Update README.md** if you added new features or changed usage
3. **Document breaking changes** in commit messages
4. **Update configuration examples** if you changed settings
5. **Add usage examples** for new features in docstrings