# showmethemoney
Trade using llm agents

A comprehensive multi-agent trading framework powered by Large Language Models (LLMs) that simulates the dynamics of real-world trading firms.

## Overview

This project integrates the [TradingAgents](https://github.com/TauricResearch/TradingAgents) framework, which deploys specialized LLM-powered agents including fundamental analysts, sentiment experts, technical analysts, traders, and risk management teams that collaboratively evaluate market conditions and make informed trading decisions.

## Quick Start

### 1. Setup Environment

```bash
# Clone and initialize
git clone --recursive https://github.com/your-username/showmethemoney.git
cd showmethemoney

# Run setup script
python setup.py
```

### 2. Configure API Keys

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
# Edit .env with your API keys
```

Required API keys:
- **FINNHUB_API_KEY**: Get from [FinnHub](https://finnhub.io/) (free tier available)
- **OPENAI_API_KEY**: Get from [OpenAI](https://platform.openai.com/api-keys)

### 3. Run Trading System

```bash
# Simple interface
python run_trading.py

# Or use the full CLI
python -m TradingAgents.cli.main

# Or run programmatically
python TradingAgents/main.py

# Apple user only (Rosetta). Python packages are installed with x86 arch type.
arch -x86_64 python run_trading.py
```

## Features

- **Multi-Agent Architecture**: Specialized agents for different aspects of trading analysis
- **Real-time Data**: Integration with financial APIs for live market data
- **Risk Management**: Sophisticated risk assessment and portfolio management
- **Interactive CLI**: User-friendly command-line interface
- **Customizable**: Configurable LLM models, debate rounds, and analysis depth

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

## Agent Types

- **Fundamentals Analyst**: Company financials and performance metrics
- **Sentiment Analyst**: Social media and public sentiment analysis
- **News Analyst**: Global news and macroeconomic indicators
- **Technical Analyst**: Technical indicators and price pattern analysis
- **Bull/Bear Researchers**: Critical assessment through structured debates
- **Trader Agent**: Final trading decisions based on comprehensive analysis
- **Risk Management**: Portfolio risk evaluation and strategy adjustment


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
