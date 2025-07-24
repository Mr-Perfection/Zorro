# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a multi-agent trading framework called "showmethemoney" that integrates the [TradingAgents](https://github.com/TauricResearch/TradingAgents) submodule. The system uses LLM-powered agents to analyze market conditions and make trading decisions through a structured workflow of analyst teams, research teams, traders, and risk management.

## Development Principles

- Always refactor and write clean and maintainable code

## Key Commands

### Setup & Installation
```bash
# Initialize the project (sets up TradingAgents submodule and all dependencies)
python setup.py

# Note: requirements.txt only contains development tools since TradingAgents
# dependencies are installed automatically via the submodule
```

### Running the Trading System
```bash
# Simple programmatic interface
python run_trading.py

# Interactive CLI with rich UI
python -m TradingAgents.cli.main

# Direct programmatic usage
python TradingAgents/main.py
```

### Development & Testing
```bash
# Run linting
black .
flake8 .

# Run type checking
mypy .

# Run tests
pytest
```

## Architecture

### Multi-Agent Workflow
The system follows a structured 5-stage workflow:

1. **Analyst Team**: Market, Social, News, and Fundamentals analysts gather and analyze data
2. **Research Team**: Bull and Bear researchers debate investment opportunities, overseen by Research Manager
3. **Trading Team**: Trader agent creates specific investment plans based on research
4. **Risk Management Team**: Aggressive, Conservative, and Neutral analysts evaluate risk
5. **Portfolio Management**: Portfolio Manager makes final trading decisions

### Core Components

- **TradingAgents/tradingagents/graph/trading_graph.py**: Main orchestration graph that coordinates all agents
- **TradingAgents/tradingagents/agents/**: Individual agent implementations organized by role
- **TradingAgents/tradingagents/dataflows/**: Data fetching utilities for various financial APIs
- **TradingAgents/cli/**: Rich CLI interface with real-time progress tracking
- **run_trading.py**: Simple entry point for running analysis
- **setup.py**: Project initialization and dependency management

### Configuration System

The system uses a centralized configuration in `TradingAgents/tradingagents/default_config.py`:
- LLM provider settings (OpenAI, Google, Anthropic)
- Debate round limits for research and risk analysis
- Data directories and caching
- API backend URLs

## Environment Setup

The project uses a `.env` file for configuration. Copy `.env.example` to `.env` and configure:

Required API keys:
- `FINNHUB_API_KEY`: Financial data from FinnHub (get from https://finnhub.io/)
- `OPENAI_API_KEY`: OpenAI API access (get from https://platform.openai.com/api-keys)

Optional API keys:
- `ANTHROPIC_API_KEY`: For Claude models
- `GOOGLE_API_KEY`: For Gemini models  
- `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT`: For sentiment analysis

Other optional variables:
- `TRADINGAGENTS_RESULTS_DIR`: Custom results directory

## Data Flow

1. Analysts fetch real-time data using utilities in `dataflows/` (YFinance, FinnHub, Reddit, Google News)
2. Data is cached in `dataflows/data_cache/` for performance
3. Agent decisions and reports are saved to `results/{ticker}/{date}/` 
4. CLI provides real-time visualization of agent progress and reports

## Key Files to Understand

- `TradingAgents/tradingagents/graph/trading_graph.py`: Core workflow orchestration
- `TradingAgents/cli/main.py`: Interactive CLI with rich UI components
- `TradingAgents/tradingagents/default_config.py`: System configuration
- `run_trading.py`: Simple programmatic interface
- `setup.py`: Project initialization and dependency setup

## Development Notes

- The project uses a git submodule for TradingAgents - always run `python setup.py` after cloning
- All agent outputs are logged to `results/{ticker}/{date}/message_tool.log`
- Reports are saved as individual markdown files in `results/{ticker}/{date}/reports/`
- The CLI uses Rich library for terminal UI with live updates
- Development dependencies include pytest, black, flake8, and mypy for testing and code quality