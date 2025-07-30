"""
Configuration management for backtrading system.
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime, date
import logging

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manages configuration loading and validation for backtrading system."""

    def __init__(self, config_path: str = "backtest_config.yaml"):
        """
        Initialize configuration manager.
        
        Args:
            config_path: Path to configuration YAML file
        """
        self.config_path = config_path
        self.config = {}
        self.load_config()

    def load_config(self) -> None:
        """Load configuration from YAML file."""
        try:
            if not os.path.exists(self.config_path):
                raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
                
            with open(self.config_path, 'r') as f:
                self.config = yaml.safe_load(f)
                
            self._validate_config()
            logger.info(f"Configuration loaded from {self.config_path}")
            
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            raise

    def _validate_config(self) -> None:
        """Validate configuration values."""
        required_sections = ['portfolio', 'trading', 'fees', 'data', 'time_range']
        
        for section in required_sections:
            if section not in self.config:
                raise ValueError(f"Missing required configuration section: {section}")
        
        # Validate portfolio settings
        portfolio = self.config['portfolio']
        if portfolio['starting_capital'] <= 0:
            raise ValueError("Starting capital must be positive")
        
        if not 0 < portfolio['position_size_pct'] <= 1:
            raise ValueError("Position size percentage must be between 0 and 1")
            
        # Validate dates
        time_range = self.config['time_range']
        try:
            start_date = datetime.strptime(time_range['start_date'], '%Y-%m-%d').date()
            end_date = datetime.strptime(time_range['end_date'], '%Y-%m-%d').date()
            
            if start_date >= end_date:
                raise ValueError("Start date must be before end date")
                
        except ValueError as e:
            if "time data" in str(e):
                raise ValueError("Invalid date format. Use YYYY-MM-DD")
            raise

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.
        
        Args:
            key: Configuration key (e.g., 'portfolio.starting_capital')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value using dot notation.
        
        Args:
            key: Configuration key (e.g., 'portfolio.starting_capital')
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
            
        config[keys[-1]] = value

    def update_time_range(self, start_date: str, end_date: str) -> None:
        """
        Update time range configuration.
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
        """
        self.set('time_range.start_date', start_date)
        self.set('time_range.end_date', end_date)
        
        # Re-validate after update
        self._validate_config()

    def update_tickers(self, tickers: List[str]) -> None:
        """
        Update ticker list.
        
        Args:
            tickers: List of ticker symbols
        """
        self.set('tickers', tickers)

    def get_starting_capital(self) -> float:
        """Get starting capital amount."""
        return self.get('portfolio.starting_capital')

    def get_position_size_pct(self) -> float:
        """Get position size percentage."""
        return self.get('portfolio.position_size_pct')

    def get_trading_frequency(self) -> str:
        """Get trading frequency."""
        return self.get('trading.frequency', 'daily')

    def get_tickers(self) -> List[str]:
        """Get list of tickers to backtest."""
        return self.get('tickers', ['NVDA'])

    def get_time_range(self) -> Dict[str, str]:
        """Get time range configuration."""
        return self.get('time_range')

    def get_fee_structure(self) -> Dict[str, float]:
        """Get fee structure configuration."""
        return self.get('fees')

    def get_llm_cost_config(self) -> Dict[str, Any]:
        """Get LLM cost tracking configuration."""
        return self.get('llm_costs')

    def should_use_cached_data(self) -> bool:
        """Check if cached data should be used."""
        return self.get('data.use_cached', True)

    def should_refresh_data(self) -> bool:
        """Check if data should be refreshed."""
        return self.get('data.refresh_data', False)

    def get_results_dir(self) -> str:
        """Get results directory path."""
        return self.get('output.results_dir', 'results')

    def get_metrics_to_calculate(self) -> List[str]:
        """Get list of metrics to calculate."""
        return self.get('reporting.metrics', [
            'total_return', 'annualized_return', 'sharpe_ratio', 
            'max_drawdown', 'win_rate', 'number_of_trades', 'total_llm_cost'
        ])

    def save_config(self, output_path: Optional[str] = None) -> None:
        """
        Save current configuration to file.
        
        Args:
            output_path: Optional path to save config. If None, uses original path.
        """
        save_path = output_path or self.config_path
        
        try:
            with open(save_path, 'w') as f:
                yaml.dump(self.config, f, default_flow_style=False, indent=2)
            logger.info(f"Configuration saved to {save_path}")
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
            raise

    def __str__(self) -> str:
        """String representation of configuration."""
        return yaml.dump(self.config, default_flow_style=False, indent=2)