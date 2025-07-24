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
```

## Features

- **Multi-Agent Architecture**: Specialized agents for different aspects of trading analysis
- **Real-time Data**: Integration with financial APIs for live market data
- **Risk Management**: Sophisticated risk assessment and portfolio management
- **Interactive CLI**: User-friendly command-line interface
- **Customizable**: Configurable LLM models, debate rounds, and analysis depth

## Agent Types

- **Fundamentals Analyst**: Company financials and performance metrics
- **Sentiment Analyst**: Social media and public sentiment analysis
- **News Analyst**: Global news and macroeconomic indicators
- **Technical Analyst**: Technical indicators and price pattern analysis
- **Bull/Bear Researchers**: Critical assessment through structured debates
- **Trader Agent**: Final trading decisions based on comprehensive analysis
- **Risk Management**: Portfolio risk evaluation and strategy adjustment

## Configuration

The system uses the TradingAgents framework configuration. You can customize:
- LLM models (OpenAI, Anthropic, Google)
- Analysis depth and debate rounds
- Online vs cached data usage
- Risk management parameters
