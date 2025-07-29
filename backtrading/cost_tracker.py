"""
LLM cost tracking for backtrading system.
"""

import logging
import re
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import json
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class LLMUsage:
    """Represents LLM usage for a single request."""
    timestamp: datetime
    model: str
    input_tokens: int
    output_tokens: int
    input_cost: float
    output_cost: float
    total_cost: float
    ticker: Optional[str] = None
    request_type: Optional[str] = None  # e.g., 'market_analysis', 'trading_decision'


@dataclass 
class TokenEstimate:
    """Estimated token usage when actual usage is not available."""
    text: str
    estimated_tokens: int
    source: str  # 'input' or 'output'


class CostTracker:
    """Tracks LLM API usage and costs during backtesting."""

    def __init__(self, cost_config: Dict[str, Any]):
        """
        Initialize cost tracker.
        
        Args:
            cost_config: LLM cost configuration from config file
        """
        self.cost_config = cost_config
        self.usage_records: List[LLMUsage] = []
        
        # Default cost rates (per 1K tokens) - updated based on 2024 pricing
        self.default_rates = {
            'gpt-4-turbo': {'input': 0.01, 'output': 0.03},
            'gpt-4o': {'input': 0.005, 'output': 0.015},
            'gpt-4o-mini': {'input': 0.00015, 'output': 0.0006},
            'o4-mini': {'input': 0.00015, 'output': 0.0006},  # Alias for gpt-4o-mini
            'claude-3-5-sonnet': {'input': 0.003, 'output': 0.015},
            'claude-3-haiku': {'input': 0.00025, 'output': 0.00125},
            'gemini-pro': {'input': 0.0005, 'output': 0.0015}
        }
        
        # Update with config values
        cost_estimation = cost_config.get('cost_estimation', {})
        for model, rates in cost_estimation.items():
            if isinstance(rates, dict):
                self.default_rates[model] = rates

    def estimate_tokens(self, text: str) -> int:
        """
        Estimate token count for text.
        Simple heuristic: ~4 characters per token on average.
        
        Args:
            text: Input text
            
        Returns:
            Estimated token count
        """
        if not text:
            return 0
        
        # Simple estimation: ~4 characters per token
        # This is a rough approximation - actual tokenization varies by model
        return max(1, len(text) // 4)

    def extract_model_from_config(self, config: Dict[str, Any]) -> str:
        """
        Extract model name from TradingAgents config.
        
        Args:
            config: TradingAgents configuration
            
        Returns:
            Model name
        """
        # Check for different model fields in config
        model_fields = ['deep_think_llm', 'quick_think_llm', 'llm_model']
        
        for field in model_fields:
            if field in config:
                return config[field]
        
        # Default fallback
        return 'gpt-4o-mini'

    def get_cost_rates(self, model: str) -> Dict[str, float]:
        """
        Get cost rates for a specific model.
        
        Args:
            model: Model name
            
        Returns:
            Dictionary with 'input' and 'output' cost rates per 1K tokens
        """
        # Normalize model name
        model_lower = model.lower()
        
        # Check exact match first
        if model in self.default_rates:
            return self.default_rates[model]
        
        # Check for partial matches
        for known_model in self.default_rates:
            if known_model.lower() in model_lower or model_lower in known_model.lower():
                return self.default_rates[known_model]
        
        # Default to GPT-4o-mini rates as fallback
        logger.warning(f"Unknown model '{model}', using GPT-4o-mini rates as fallback")
        return self.default_rates['gpt-4o-mini']

    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> Tuple[float, float, float]:
        """
        Calculate cost for LLM usage.
        
        Args:
            model: Model name
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            
        Returns:
            Tuple of (input_cost, output_cost, total_cost)
        """
        rates = self.get_cost_rates(model)
        
        # Costs are per 1K tokens
        input_cost = (input_tokens / 1000) * rates['input']
        output_cost = (output_tokens / 1000) * rates['output']
        total_cost = input_cost + output_cost
        
        return input_cost, output_cost, total_cost

    def record_usage(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int,
        timestamp: Optional[datetime] = None,
        ticker: Optional[str] = None,
        request_type: Optional[str] = None
    ) -> LLMUsage:
        """
        Record LLM usage.
        
        Args:
            model: Model name
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            timestamp: Request timestamp (defaults to now)
            ticker: Associated ticker symbol
            request_type: Type of request
            
        Returns:
            LLMUsage record
        """
        if timestamp is None:
            timestamp = datetime.now()
        
        input_cost, output_cost, total_cost = self.calculate_cost(
            model, input_tokens, output_tokens
        )
        
        usage = LLMUsage(
            timestamp=timestamp,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            input_cost=input_cost,
            output_cost=output_cost,
            total_cost=total_cost,
            ticker=ticker,
            request_type=request_type
        )
        
        self.usage_records.append(usage)
        
        logger.debug(f"Recorded LLM usage: {model} - {input_tokens}+{output_tokens} tokens = ${total_cost:.4f}")
        
        return usage

    def estimate_usage_from_text(
        self,
        model: str,
        input_text: str,
        output_text: str,
        timestamp: Optional[datetime] = None,
        ticker: Optional[str] = None,
        request_type: Optional[str] = None
    ) -> LLMUsage:
        """
        Estimate and record usage from input/output text.
        
        Args:
            model: Model name
            input_text: Input text to model
            output_text: Output text from model
            timestamp: Request timestamp
            ticker: Associated ticker symbol
            request_type: Type of request
            
        Returns:
            LLMUsage record with estimated tokens
        """
        input_tokens = self.estimate_tokens(input_text)
        output_tokens = self.estimate_tokens(output_text)
        
        return self.record_usage(
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            timestamp=timestamp,
            ticker=ticker,
            request_type=request_type
        )

    def parse_agent_logs(self, log_file_path: str) -> List[LLMUsage]:
        """
        Parse TradingAgents logs to extract LLM usage.
        
        Args:
            log_file_path: Path to log file
            
        Returns:
            List of parsed LLM usage records
        """
        usage_records = []
        
        try:
            with open(log_file_path, 'r') as f:
                log_content = f.read()
            
            # Pattern to match typical LLM API call logs
            # This would need to be adapted based on actual log format
            patterns = [
                r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}).*model[:\s]+([\w-]+).*tokens[:\s]+(\d+)',
                r'API call.*model[:\s]+([\w-]+).*input[:\s]+(\d+).*output[:\s]+(\d+)',
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, log_content, re.IGNORECASE)
                for match in matches:
                    # Parse based on pattern match groups
                    # This is a simplified example
                    pass
            
        except Exception as e:
            logger.warning(f"Could not parse log file {log_file_path}: {e}")
        
        return usage_records

    def get_total_cost(self, ticker: Optional[str] = None) -> float:
        """
        Get total LLM cost.
        
        Args:
            ticker: Optional ticker to filter by
            
        Returns:
            Total cost
        """
        filtered_records = self.usage_records
        if ticker:
            filtered_records = [r for r in self.usage_records if r.ticker == ticker]
        
        return sum(record.total_cost for record in filtered_records)

    def get_cost_by_model(self, ticker: Optional[str] = None) -> Dict[str, float]:
        """
        Get cost breakdown by model.
        
        Args:
            ticker: Optional ticker to filter by
            
        Returns:
            Dictionary mapping model name to total cost
        """
        filtered_records = self.usage_records
        if ticker:
            filtered_records = [r for r in self.usage_records if r.ticker == ticker]
        
        cost_by_model = {}
        for record in filtered_records:
            cost_by_model[record.model] = cost_by_model.get(record.model, 0) + record.total_cost
        
        return cost_by_model

    def get_usage_summary(self) -> Dict[str, Any]:
        """Get comprehensive usage summary."""
        if not self.usage_records:
            return {
                'total_cost': 0.0,
                'total_requests': 0,
                'total_input_tokens': 0,
                'total_output_tokens': 0,
                'cost_by_model': {},
                'requests_by_model': {}
            }
        
        total_cost = sum(r.total_cost for r in self.usage_records)
        total_input_tokens = sum(r.input_tokens for r in self.usage_records)
        total_output_tokens = sum(r.output_tokens for r in self.usage_records)
        
        cost_by_model = self.get_cost_by_model()
        requests_by_model = {}
        for record in self.usage_records:
            requests_by_model[record.model] = requests_by_model.get(record.model, 0) + 1
        
        return {
            'total_cost': total_cost,
            'total_requests': len(self.usage_records),
            'total_input_tokens': total_input_tokens,
            'total_output_tokens': total_output_tokens,
            'cost_by_model': cost_by_model,
            'requests_by_model': requests_by_model,
            'average_cost_per_request': total_cost / len(self.usage_records) if self.usage_records else 0
        }

    def get_usage_dataframe(self) -> pd.DataFrame:
        """Get usage records as a pandas DataFrame."""
        if not self.usage_records:
            return pd.DataFrame()
        
        records_data = []
        for record in self.usage_records:
            records_data.append({
                'timestamp': record.timestamp,
                'model': record.model,
                'ticker': record.ticker,
                'request_type': record.request_type,
                'input_tokens': record.input_tokens,
                'output_tokens': record.output_tokens,
                'input_cost': record.input_cost,
                'output_cost': record.output_cost,
                'total_cost': record.total_cost
            })
        
        return pd.DataFrame(records_data)

    def save_usage_log(self, output_path: str) -> None:
        """
        Save usage records to CSV file.
        
        Args:
            output_path: Path to save CSV file
        """
        df = self.get_usage_dataframe()
        if not df.empty:
            df.to_csv(output_path, index=False)
            logger.info(f"LLM usage log saved to {output_path}")
        else:
            logger.warning("No usage records to save")

# Tuple import fix
from typing import Tuple