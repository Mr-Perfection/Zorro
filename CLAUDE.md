# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

### Before starting work

- Read the `README.md` file to understand the project.
- Always in plan mode to make a plan
- After getting the plan, make sure you write the plan to `.claude/tasks/TASK_NAME.md`.  
- The plan should be a detailed implementation plan and the reasoning behind them, as well as tasks broken down.  
- If the task requires external knowledge or a certain package, also research to get the latest knowledge (use Task tool for research).  
- Don’t over plan it, always think MVP.  
- Once you write the plan, firstly ask me to review it. **Do not continue until I approve the plan.**

### While implementing

- You should update the plan as you work.  
- After you complete tasks in the plan, you should update and append detailed descriptions of the changes you made, so following tasks can be easily handed over to other engineers.

## Development Principles

- Always refactor and write clean and maintainable code

## Key Commands

### Setup & Installation

#### For Apple Silicon Users (M1/M2/M3 Macs)
If you're running under x86_64 emulation (Rosetta), you may encounter architecture compatibility issues. Add `arch -x86_64` in front of python command to specify the arch. i.e. `arch -x86_64 python run_trading.py`.

```bash
# Initialize the project (sets up TradingAgents submodule and all dependencies)  
python setup.py

```

#### System Requirements
- Python 3.10+ (verified during setup)
- UV package manager (install with: `curl -LsSf https://astral.sh/uv/install.sh | sh`)
- Git (for TradingAgents submodule)

#### Architecture Notes
The setup automatically handles:
- TradingAgents submodule initialization
- Virtual environment creation with correct architecture
- Dependency installation for both TradingAgents and project requirements

**Note**: requirements.txt only contains development tools since TradingAgents dependencies are installed automatically via the submodule.

### Running the Trading System
```bash
# Simple programmatic interface
python run_trading.py

# Interactive CLI with rich UI
python -m TradingAgents.cli.main

# Direct programmatic usage
python TradingAgents/main.py
```


## Development Notes

- The project uses a git submodule for TradingAgents - always run `python setup.py` after cloning
- All agent outputs are logged to `results/{ticker}/{date}/message_tool.log`
- Reports are saved as individual markdown files in `results/{ticker}/{date}/reports/`
- The CLI uses Rich library for terminal UI with live updates
- Development dependencies include pytest, black, flake8, and mypy for testing and code quality