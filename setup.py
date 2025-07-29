#!/usr/bin/env python3
"""
UV-optimized setup script for showmethemoney trading project.
This script sets up the project using UV package manager for better dependency management.
"""

import os
import sys
import subprocess
from pathlib import Path

def load_env_file(env_path):
    """Load environment variables from .env file."""
    if not env_path.exists():
        return False
    
    try:
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    if value and not value.startswith('your_'):
                        os.environ[key] = value
        return True
    except Exception as e:
        print(f"Warning: Error loading .env file: {e}")
        return False

def check_api_keys():
    """Check if required API keys are configured."""
    required_keys = ["FINNHUB_API_KEY", "OPENAI_API_KEY"]
    missing_keys = []
    configured_keys = []
    
    for key in required_keys:
        value = os.getenv(key)
        if not value or value.startswith('your_'):
            missing_keys.append(key)
        else:
            configured_keys.append(key)
    
    return configured_keys, missing_keys

def run_command(cmd, cwd=None, env_vars=None):
    """Run a shell command and return the result."""
    try:
        env = os.environ.copy()
        if env_vars:
            env.update(env_vars)
            
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, env=env)
        if result.returncode != 0:
            print(f"Error running command: {cmd}")
            print(f"Error output: {result.stderr}")
            return False
        return True
    except Exception as e:
        print(f"Exception running command: {cmd}, Error: {e}")
        return False

def main():
    """Main setup function."""
    project_root = Path(__file__).parent.absolute()
    trading_agents_path = project_root / "TradingAgents"
    env_file = project_root / ".env"
    env_example_file = project_root / ".env.example"
    
    print("🚀 Initializing showmethemoney trading project with UV...")
    
    # Load environment variables from .env file
    print("🔧 Loading environment configuration...")
    if load_env_file(env_file):
        print("✅ Environment variables loaded from .env file")
    elif env_example_file.exists():
        print("⚠️  .env file not found, but .env.example exists")
        print("📝 Please copy .env.example to .env and fill in your API keys:")
        print(f"   cp {env_example_file} {env_file}")
    else:
        print("⚠️  No .env file found")
    
    # Check if TradingAgents directory exists and has content
    if not trading_agents_path.exists() or not list(trading_agents_path.iterdir()):
        print("📦 Initializing TradingAgents submodule...")
        if not run_command("git submodule update --init --recursive", cwd=project_root):
            print("❌ Failed to initialize git submodules")
            return False
        print("✅ TradingAgents submodule initialized")
    else:
        print("✅ TradingAgents submodule already exists")
    
    # Check Python version
    python_version = sys.version_info
    if python_version < (3, 10):
        print(f"❌ Python 3.10+ required, found {python_version.major}.{python_version.minor}")
        return False
    print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro} is compatible")
    
    # Check if UV is available
    print("📦 Checking UV package manager...")
    uv_available = run_command("uv --version", cwd=project_root)
    
    if not uv_available:
        print("❌ UV package manager not found. Please install UV first:")
        print("   curl -LsSf https://astral.sh/uv/install.sh | sh")
        return False
    
    print("✅ UV package manager detected")
    
    # Create virtual environment with UV if it doesn't exist
    venv_path = project_root / ".venv"
    if not venv_path.exists():
        print("📦 Creating UV virtual environment...")
        if not run_command("uv venv", cwd=project_root):
            print("❌ Failed to create UV virtual environment")
            return False
        print("✅ UV virtual environment created")
    else:
        print("✅ UV virtual environment already exists")
    
    # Install TradingAgents dependencies directly using UV
    print("📦 Installing TradingAgents dependencies...")
    trading_agents_requirements = trading_agents_path / "requirements.txt"
    if trading_agents_requirements.exists():
        if not run_command(f"uv pip install -r {trading_agents_requirements}", cwd=project_root):
            print("❌ Failed to install TradingAgents requirements with UV")
            return False
        print("✅ TradingAgents dependencies installed with UV")
    
    # Install TradingAgents package in editable mode
    print("📦 Installing TradingAgents package...")
    if not run_command(f"uv pip install -e {trading_agents_path}", cwd=project_root):
        print("❌ Failed to install TradingAgents package")
        return False
    print("✅ TradingAgents package installed")
    
    # Install project dependencies
    print("📦 Installing project dependencies...")
    project_requirements_file = project_root / "requirements.txt"
    if project_requirements_file.exists():
        if not run_command(f"uv pip install -r {project_requirements_file}", cwd=project_root):
            print("❌ Failed to install project requirements with UV")
            return False
        print("✅ Project dependencies installed with UV")
    
    # Update UV lock file to include all dependencies
    print("📦 Updating UV requirements snapshot...")
    if not run_command("uv pip freeze > uv-requirements.txt", cwd=project_root):
        print("⚠️  Could not create uv-requirements.txt")
    else:
        print("✅ UV requirements snapshot created")
    
    # Check API key configuration
    print("\n🔑 Checking API key configuration...")
    configured_keys, missing_keys = check_api_keys()
    
    if configured_keys:
        print(f"✅ Configured API keys: {', '.join(configured_keys)}")
    
    if missing_keys:
        print(f"⚠️  Missing API keys: {', '.join(missing_keys)}")
        print("\n📝 To configure missing API keys:")
        print(f"   1. Edit your .env file: {env_file}")
        print("   2. Add the following lines with your actual API keys:")
        for key in missing_keys:
            if key == "FINNHUB_API_KEY":
                print(f"      {key}=your_finnhub_api_key  # Get from https://finnhub.io/")
            elif key == "OPENAI_API_KEY":
                print(f"      {key}=your_openai_api_key  # Get from https://platform.openai.com/api-keys")
            else:
                print(f"      {key}=your_api_key")
    
    print("\n🎉 UV setup complete!")
    
    if not missing_keys:
        print("\n🚀 Ready to run! Try one of these commands:")
        print("   uv run python -m TradingAgents.cli.main   # Interactive CLI")
        print("   uv run python run_trading.py             # Simple interface")
        print("   uv run python run_backtrading.py         # Backtrading")
        print("   uv run python TradingAgents/main.py      # Direct usage")
        print("\n   Or activate the UV environment first:")
        print("   source .venv/bin/activate  # then use regular python commands")
    else:
        print(f"\n📋 Next steps:")
        print(f"   1. Configure your API keys in {env_file}")
        print("   2. Run the trading system with:")
        print("      uv run python -m TradingAgents.cli.main")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)