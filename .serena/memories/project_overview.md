# Show Me The Money - Project Overview

## Purpose
A comprehensive multi-agent trading framework powered by Large Language Models (LLMs) that simulates the dynamics of real-world trading firms. The system integrates the TradingAgents framework which deploys specialized LLM-powered agents including fundamental analysts, sentiment experts, technical analysts, traders, and risk management teams that collaboratively evaluate market conditions and make informed trading decisions.

## Core Features
- **Multi-Agent Architecture**: Specialized agents for different aspects of trading analysis
- **Real-time Data Integration**: Live market data via financial APIs (FinnHub, YFinance)
- **Paper Trading**: Real-time paper trading functionality using Alpaca's API
- **Backtesting**: Historical trading simulation capabilities
- **Risk Management**: Sophisticated risk assessment and portfolio management
- **Interactive CLI**: Rich terminal UI with live updates and progress tracking
- **Customizable LLM Models**: Support for OpenAI, Anthropic, Google models

## Tech Stack
- **Language**: Python 3.12+ (supports 3.10+)
- **Package Manager**: UV (modern Python package manager)
- **LLM Integration**: OpenAI, Anthropic Claude, Google Gemini
- **Trading APIs**: Alpaca (paper trading), FinnHub (market data), YFinance
- **Data Analysis**: pandas, numpy, matplotlib, seaborn
- **Social Data**: Reddit API for sentiment analysis
- **Testing**: pytest with comprehensive unit test coverage
- **Code Quality**: black (formatting), flake8 (linting), mypy (type checking)
- **CLI Framework**: Rich library for terminal UI

## Architecture Overview
The system follows a structured 5-stage workflow:

1. **Analyst Team**: Market, Social, News, and Fundamentals analysts gather and analyze data
2. **Research Team**: Bull and Bear researchers debate investment opportunities, overseen by Research Manager
3. **Trading Team**: Trader agent creates specific investment plans based on research
4. **Risk Management Team**: Aggressive, Conservative, and Neutral analysts evaluate risk
5. **Portfolio Management**: Portfolio Manager makes final trading decisions

## Key Components
- **TradingAgents Submodule**: Core multi-agent trading framework (private Git submodule)
- **Paper Trading Module**: Real-time trading with Alpaca API integration
- **Backtesting Module**: Historical simulation and performance analysis
- **Configuration System**: Centralized config management with .env file support
- **CLI Interface**: Rich terminal UI with real-time agent progress tracking
- **Results System**: Comprehensive logging and report generation

## Environment Requirements
- Python 3.10+ (verified during setup)
- UV package manager (curl -LsSf https://astral.sh/uv/install.sh | sh)
- Git (for TradingAgents submodule)
- Required API Keys: FINNHUB_API_KEY, OPENAI_API_KEY
- Optional API Keys: ANTHROPIC_API_KEY, GOOGLE_API_KEY, Reddit credentials, Alpaca keys