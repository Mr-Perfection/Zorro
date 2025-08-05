"""
Configuration management for papertrading module.
"""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path

from .exceptions import ConfigurationError


class PaperTradingConfig:
    """Configuration manager for paper trading with Alpaca integration."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_path: Path to configuration file. If None, uses default in papertrading module.
        """
        if config_path is None:
            # Use default config in papertrading module directory
            module_dir = Path(__file__).parent
            self.config_path = str(module_dir / "papertrading_config.yaml")
        else:
            self.config_path = config_path
        
        self.config = self._load_config()
        self._validate_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file."""
        if not os.path.exists(self.config_path):
            raise ConfigurationError(
                f"Configuration file not found: {self.config_path}. "
                f"Please create one using the template or run with --create-config"
            )
        
        try:
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
            return config or {}
        except Exception as e:
            raise ConfigurationError(f"Error loading config file {self.config_path}: {e}")

    def _validate_config(self) -> None:
        """Validate configuration values."""
        try:
            # Check required sections
            if 'papertrading' not in self.config:
                raise ConfigurationError("Missing 'papertrading' section in config")
            
            pt_config = self.config['papertrading']
            
            if 'alpaca' not in pt_config:
                raise ConfigurationError("Missing 'alpaca' section in papertrading config")
            
            # Validate Alpaca credentials
            api_key = self.get_alpaca_api_key()
            secret_key = self.get_alpaca_secret_key()
            
            if not api_key:
                raise ConfigurationError(
                    "Alpaca API key not set. Set ALPACA_API_KEY environment variable."
                )
            
            if not secret_key:
                raise ConfigurationError(
                    "Alpaca secret key not set. Set ALPACA_SECRET_KEY environment variable."
                )
            
            # Validate trading parameters
            trading_config = pt_config.get('trading', {})
            max_pos_size = trading_config.get('max_position_size_pct', 0.10)
            if not 0 < max_pos_size <= 1.0:
                raise ConfigurationError(
                    f"max_position_size_pct must be between 0 and 1.0, got {max_pos_size}"
                )
            
        except KeyError as e:
            raise ConfigurationError(f"Missing configuration key: {e}")

    def get_alpaca_api_key(self) -> str:
        """Get Alpaca API key from environment variable."""
        return os.getenv('ALPACA_API_KEY', '')

    def get_alpaca_secret_key(self) -> str:
        """Get Alpaca secret key from environment variable."""
        return os.getenv('ALPACA_SECRET_KEY', '')

    def is_paper_trading(self) -> bool:
        """Check if paper trading is enabled."""
        return self.config['papertrading']['alpaca'].get('paper', True)

    def get_base_url(self) -> str:
        """Get Alpaca base URL based on paper trading setting."""
        base_url = self.config['papertrading']['alpaca'].get('base_url')
        if base_url:
            return base_url
        
        # Auto-determine based on paper trading setting
        if self.is_paper_trading():
            return "https://paper-api.alpaca.markets"
        else:
            return "https://api.alpaca.markets"

    def get_max_position_size_pct(self) -> float:
        """Get maximum position size as percentage of portfolio."""
        return self.config['papertrading']['trading'].get('max_position_size_pct', 0.10)

    def get_default_order_type(self) -> str:
        """Get default order type."""
        return self.config['papertrading']['trading'].get('default_order_type', 'market')

    def get_execution_schedule(self) -> str:
        """Get execution schedule type."""
        return self.config['papertrading']['trading'].get('execution_schedule', 'manual')

    def get_interval_minutes(self) -> int:
        """Get interval minutes for scheduled execution."""
        return self.config['papertrading']['trading'].get('interval_minutes', 60)

    def is_market_hours_only(self) -> bool:
        """Check if trading should only happen during market hours."""
        return self.config['papertrading']['trading'].get('market_hours_only', True)

    def get_max_orders_per_day(self) -> int:
        """Get maximum orders per day limit."""
        return self.config['papertrading']['trading'].get('max_orders_per_day', 100)

    def get_min_cash_reserve(self) -> float:
        """Get minimum cash reserve requirement."""
        return self.config['papertrading']['risk_management'].get('min_cash_reserve', 1000.0)

    def get_allowed_order_types(self) -> list:
        """Get list of allowed order types."""
        return self.config['papertrading']['risk_management'].get(
            'allowed_order_types', ['market', 'limit']
        )

    def get_logging_level(self) -> str:
        """Get logging level."""
        return self.config.get('logging', {}).get('level', 'INFO')

    def should_log_to_file(self) -> bool:
        """Check if logging to file is enabled."""
        return self.config.get('logging', {}).get('log_to_file', True)

    def get_log_filename(self) -> str:
        """Get log filename."""
        return self.config.get('logging', {}).get('log_filename', 'papertrading.log')

    def update(self, key: str, value: Any) -> None:
        """
        Update a configuration value using dot notation.
        
        Examples:
            config.update('papertrading.trading.max_position_size_pct', 0.15)
            config.update('papertrading.alpaca.paper', False)
            config.update('logging.level', 'DEBUG')
        """
        keys = key.split('.')
        config = self.config
        
        # Navigate to the parent of the final key
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # Set the final value
        config[keys[-1]] = value

    def save_config(self, path: Optional[str] = None) -> None:
        """Save current configuration to file."""
        save_path = path or self.config_path
        try:
            with open(save_path, 'w') as f:
                yaml.dump(self.config, f, default_flow_style=False, indent=2)
        except Exception as e:
            raise ConfigurationError(f"Error saving config to {save_path}: {e}")

    @staticmethod
    def create_config_from_template(config_path: str, template_path: Optional[str] = None) -> None:
        """
        Create a configuration file from template.
        
        Args:
            config_path: Path where to create the config file
            template_path: Path to template file (defaults to papertrading_config.yaml.example)
        """
        if template_path is None:
            # Look for template in same directory as this module
            module_dir = Path(__file__).parent
            template_path = str(module_dir / "papertrading_config.yaml.example")
        
        if not os.path.exists(template_path):
            raise ConfigurationError(f"Template file not found: {template_path}")
        
        try:
            # Copy template to config path
            import shutil
            shutil.copy2(template_path, config_path)
        except Exception as e:
            raise ConfigurationError(f"Error creating config from template: {e}")