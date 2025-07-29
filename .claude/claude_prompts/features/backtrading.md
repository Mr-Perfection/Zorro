# Backtrading feature

Use backtrader to implement the simulated environment for the trades by llm.

## What should backtrading feature do?
backtrading simulation should do the following:
- execute the trades based on trading decisions by the LMMs in the past time range (i.e. 01/01/2025 - 03/01/2025) that user can choose with the time interval which is configurable (Default to per day) that the trade will take place.
- should record the trades it took, realized profits and losses (including  fees), and cost of token usage by the LLMs.
- create visualization for the trades on the stock chart.
- should save the all the reports from the trading activities by the LLM agents. For example, /Users/stephenlee/showmethemoney/TradingAgents/results/SPY/2025-07-23/reports.

## Clarifications
Should the backtrading feature:
  - Paper trading simulation (simulate trades with virtual portfolio)?
  Yes (Paper trading).
  - Record hypothetical trades based on LLM decisions but don't actually
  execute?
  Yes
  - What should be the starting capital for the simulation?
  Default $100,000 (configurable)

  2. Portfolio Parameters

  - What position sizing strategy should be used (e.g., fixed dollar amount,
  percentage of portfolio, based on conviction level)?
  percentage of portfolio (e.g., 10% per position, make it configurable).
  - What trading fees should we simulate (e.g., $0 commission, $5 per trade,
  percentage-based)?
  simulate based on https://www.interactivebrokers.com/en/pricing/commissions-home.php

  - Should we implement stop-losses or other risk management rules beyond what
   the agents decide?
Default: Agent-defined, with optional override via config.
  3. Time Range & Data

  - How should users specify the backtesting period (command line args, config
   file, interactive input)?
   via config file (backtest_config.yaml)

  - Should we use cached data from the existing dataflows or fetch fresh 
  historical data?
  Use cached data if available, otherwise fetch from source (e.g., Yahoo Finance via yfinance)Allow override with --refresh CLI flag


  - What frequency of trading decisions (daily, weekly, based on specific
  dates)?
  Default: Daily
  Configurable: daily, weekly, custom date list

  4. LLM Cost Tracking

  - How should we calculate token usage costs? Based on:
    - Actual API calls made during backtesting?
    - Estimated costs based on model types and message lengths?
    - Fixed cost per analysis session?
  
  Actual API usage logs (recommended if logging middleware exists).
  Fallback to estimation based on Model used (gpt-4-turbo, etc.) and Input + output token length.
  

  5. Results & Reporting

  - You mentioned saving reports to /Users/stephenlee/showmethemoney/TradingAg
  ents/results/SPY/2025-07-23/reports - should this be the new format, or
  should we continue using the existing eval_results structure?

  Currently, reports are being stored in 
  /Users/stephenlee/showmethemoney/TradingAgents/results/{ticker}/{date}/
  
  New format should be:

  /Users/stephenlee/showmethemoney/results/{ticker}/{date}/
  ├── configs.json
  ├── full_states_log_{date}.json
  ├── trades.csv
  ├── metrics.json
  ├── chart.png
  └── llm_costs.csv
  └── final_trade_decision.md 
  └── fundamentals_report.md 
  └── ...

Visualization (i.e. https://www.backtrader.com/docu/plotting/plotting/)
	•	Use matplotlib:
	•	Stock price chart
	•	Buy/sell points
	•	Cumulative returns
	•	LLM cost over time

  - What specific metrics should be tracked (total return, Sharpe ratio, max
  drawdown, win rate, etc.)?
Key Metrics to Track
✅ Total Return
✅ Annualized Return
✅ Sharpe Ratio
✅ Max Drawdown
✅ Win Rate
✅ Number of Trades
✅ Realized vs. Unrealized PnL
✅ Total LLM Cost

6. Integration Method
 Should this be implemented as:  Separate script (e.g., python run_backtrading.py)