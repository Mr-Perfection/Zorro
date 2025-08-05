"""
Comprehensive unit tests for papertrading/engine.py covering all edge cases.
Refactored for conciseness while maintaining full coverage.
"""

import pytest
import logging
from datetime import datetime, date
from unittest.mock import Mock, patch
from typing import Dict, Any

from papertrading.engine import PaperTradingEngine, PaperTradingExecutor
from papertrading.exceptions import PaperTradingError
from constants import TradingAction, RequestType, DEFAULT_LLM_MODEL


# ===== SHARED FIXTURES =====

@pytest.fixture
def mock_config():
    """Standard mock configuration."""
    config = Mock()
    config.get_logging_level.return_value = 'INFO'
    config.should_log_to_file.return_value = True
    config.get_log_filename.return_value = 'test.log'
    config.get_alpaca_api_key.return_value = 'test_key'
    config.get_alpaca_secret_key.return_value = 'test_secret'  
    config.is_paper_trading.return_value = True
    config.get_max_position_size_pct.return_value = 0.10
    config.is_market_hours_only.return_value = True
    return config


@pytest.fixture
def mock_alpaca():
    """Standard mock AlpacaManager."""
    manager = Mock()
    manager.paper = True
    manager.is_market_open.return_value = True
    manager.get_current_price.return_value = 150.0
    
    # Mock account
    account = Mock()
    account.portfolio_value = 10000.0
    account.buying_power = 5000.0
    account.cash = 2000.0
    account.equity = 8000.0
    account.long_market_value = 6000.0
    account.daytrade_count = 0
    account.pattern_day_trader = False
    manager.get_account_info.return_value = account
    
    # Mock position
    position = Mock()
    position.symbol = 'AAPL'
    position.qty = 10.0
    position.market_value = 1500.0
    position.unrealized_pl = 50.0
    position.unrealized_plpc = 0.033
    manager.get_positions.return_value = [position]
    manager.get_position.return_value = position
    
    # Mock order
    order = Mock()
    order.id = 'order_123'
    manager.submit_market_order.return_value = order
    
    return manager


@pytest.fixture
def mock_agents():
    """Standard mock TradingAgentsGraph."""
    agents = Mock()
    agents.propagate.return_value = (
        {'final_trade_decision': 'BUY', 'analyst_report': 'Strong buy'}, 'BUY'
    )
    return agents


@pytest.fixture  
def mock_cost_tracker():
    """Standard mock CostTracker."""
    tracker = Mock()
    tracker.estimate_usage_from_text.return_value = None
    tracker.get_usage_summary.return_value = {
        'total_cost': 0.05, 'total_requests': 1, 'models_used': ['gpt-4o-mini']
    }
    return tracker


@pytest.fixture
def engine(mock_config):
    """PaperTradingEngine with mocked config."""
    with patch('papertrading.engine.PaperTradingConfig', return_value=mock_config):
        return PaperTradingEngine()


@pytest.fixture
def executor(mock_alpaca):
    """PaperTradingExecutor with mocked dependencies."""
    with patch('papertrading.engine.TradingExecutor') as mock_executor_class:
        executor = PaperTradingExecutor(mock_alpaca, {'portfolio': {'position_size_pct': 0.10}})
        executor.executor = mock_executor_class.return_value
        return executor


# ===== HELPER FUNCTIONS =====

def setup_engine_components(engine, alpaca=None, agents=None, tracker=None, executor=None):
    """Helper to setup engine components."""
    engine.alpaca_manager = alpaca
    engine.trading_agents = agents
    engine.cost_tracker = tracker
    engine.executor = executor


def create_mock_decision(action, position_size_pct=0.10):
    """Helper to create mock trading decision."""
    decision = Mock()
    decision.action = action
    decision.position_size_pct = position_size_pct
    return decision


# ===== ENGINE TESTS =====

class TestPaperTradingEngine:
    """Tests for PaperTradingEngine class."""
    
    @pytest.mark.parametrize("config_path,expected_path", [
        (None, None),
        ('custom.yaml', 'custom.yaml'),
    ])
    def test_init(self, mock_config, config_path, expected_path):
        """Test engine initialization with different config paths."""
        with patch('papertrading.engine.PaperTradingConfig', return_value=mock_config) as mock_cls:
            engine = PaperTradingEngine(config_path)
            
            if expected_path:
                mock_cls.assert_called_once_with(expected_path)
            assert engine.config == mock_config
            assert engine.session_orders == []
            assert isinstance(engine.session_start_time, datetime)

    def test_init_config_error(self):
        """Test initialization with config error."""
        with patch('papertrading.engine.PaperTradingConfig', side_effect=Exception("Config error")):
            with pytest.raises(Exception, match="Config error"):
                PaperTradingEngine()

    @pytest.mark.parametrize("level,log_to_file,expected_handlers", [
        ('INFO', False, 1),
        ('DEBUG', True, 2),
        ('ERROR', True, 2),
    ])
    def test_setup_logging(self, engine, level, log_to_file, expected_handlers):
        """Test logging setup with various configurations."""
        engine.config.get_logging_level.return_value = level
        engine.config.should_log_to_file.return_value = log_to_file
        
        with patch('logging.basicConfig') as mock_config:
            engine.setup_logging()
            
            mock_config.assert_called_once()
            handlers = mock_config.call_args[1]['handlers']
            assert len(handlers) == expected_handlers

    def test_setup_logging_invalid_level(self, engine):
        """Test logging setup with invalid level."""
        engine.config.get_logging_level.return_value = 'INVALID'
        engine.config.should_log_to_file.return_value = False
        
        # Invalid level should raise AttributeError
        with pytest.raises(AttributeError, match="module 'logging' has no attribute 'INVALID'"):
            engine.setup_logging()

    @pytest.mark.parametrize("failure_component,exception_msg", [
        ('AlpacaManager', 'Alpaca failed'),
        ('CostTracker', 'Cost tracker failed'),
        ('TradingAgentsGraph', 'Agents failed'),
    ])
    def test_initialize_components_failures(self, engine, failure_component, exception_msg):
        """Test component initialization failures."""
        patches = {
            'AlpacaManager': Mock(),
            'CostTracker': Mock(),
            'PaperTradingExecutor': Mock(),
            'TradingAgentsGraph': Mock(),
        }
        patches[failure_component] = Mock(side_effect=Exception(exception_msg))
        
        with patch.multiple('papertrading.engine', **patches):
            with pytest.raises(PaperTradingError, match="Component initialization failed"):
                engine.initialize_components()

    def test_initialize_components_success(self, engine, mock_alpaca, mock_agents, mock_cost_tracker):
        """Test successful component initialization."""
        with patch('papertrading.engine.AlpacaManager', return_value=mock_alpaca), \
             patch('papertrading.engine.CostTracker', return_value=mock_cost_tracker), \
             patch('papertrading.engine.PaperTradingExecutor') as mock_exec, \
             patch('papertrading.engine.TradingAgentsGraph', return_value=mock_agents):
            
            engine.initialize_components()
            
            assert engine.alpaca_manager == mock_alpaca
            assert engine.cost_tracker == mock_cost_tracker
            assert engine.trading_agents == mock_agents
            mock_exec.assert_called_once()

    @pytest.mark.parametrize("agents_return,expected_decision", [
        (({'final_trade_decision': 'BUY'}, 'BUY'), 'BUY'),
        (({}, None), None),
        (({'final_trade_decision': 'SELL'}, 'SELL'), 'SELL'),
    ])
    def test_run_agent_analysis_success(self, engine, mock_agents, mock_cost_tracker, 
                                      agents_return, expected_decision):
        """Test agent analysis with various return values."""
        mock_agents.propagate.return_value = agents_return
        setup_engine_components(engine, agents=mock_agents, tracker=mock_cost_tracker)
        
        state, decision = engine.run_agent_analysis('AAPL', date(2024, 1, 1))
        
        assert decision == expected_decision
        mock_agents.propagate.assert_called_once_with('AAPL', '2024-01-01')
        mock_cost_tracker.estimate_usage_from_text.assert_called_once()

    def test_run_agent_analysis_failure(self, engine, mock_cost_tracker):
        """Test agent analysis with propagation failure."""
        mock_agents = Mock()
        mock_agents.propagate.side_effect = Exception("Propagation failed")
        setup_engine_components(engine, agents=mock_agents, tracker=mock_cost_tracker)
        
        state, decision = engine.run_agent_analysis('AAPL', date(2024, 1, 1))
        
        assert state == {}
        assert decision == "HOLD"

    def test_run_agent_analysis_complex_state(self, engine, mock_cost_tracker):
        """Test cost tracking with various data types in state."""
        mock_agents = Mock()
        complex_state = {
            'final_trade_decision': 'BUY',
            'analyst_report': 'Report text',
            'numeric': 123.45,
            'boolean': True,
            'nested': {'key': 'value'},
            'list': [1, 2, 3]
        }
        mock_agents.propagate.return_value = (complex_state, 'BUY')
        setup_engine_components(engine, agents=mock_agents, tracker=mock_cost_tracker)
        
        state, decision = engine.run_agent_analysis('AAPL', date(2024, 1, 1))
        
        assert decision == 'BUY'
        mock_cost_tracker.estimate_usage_from_text.assert_called_once()

    @pytest.mark.parametrize("market_open,price_error,expected_success,expected_msg", [
        (False, None, False, 'Market is closed'),
        (True, Exception("Price error"), False, 'Failed to get current price'),
        (True, None, True, None),
    ])
    def test_execute_trade_scenarios(self, engine, mock_alpaca, mock_agents, 
                                   mock_cost_tracker, market_open, price_error, 
                                   expected_success, expected_msg):
        """Test various trade execution scenarios."""
        mock_alpaca.is_market_open.return_value = market_open
        if price_error:
            mock_alpaca.get_current_price.side_effect = price_error
        
        mock_executor = Mock()
        mock_executor.execute_decision.return_value = (True, "✅ BUY executed")
        
        setup_engine_components(engine, mock_alpaca, mock_agents, mock_cost_tracker, mock_executor)
        
        result = engine.execute_trade('AAPL')
        
        assert result['success'] == expected_success
        if expected_msg:
            assert expected_msg in result['message']
        assert result['ticker'] == 'AAPL'

    def test_execute_trade_full_success(self, engine, mock_alpaca, mock_agents, mock_cost_tracker):
        """Test complete successful trade execution."""
        mock_executor = Mock()
        mock_executor.execute_decision.return_value = (True, "✅ BUY 10 shares")
        setup_engine_components(engine, mock_alpaca, mock_agents, mock_cost_tracker, mock_executor)
        
        result = engine.execute_trade('AAPL', date(2024, 1, 15))
        
        assert result['success'] is True
        assert result['decision'] == 'BUY'
        assert result['current_price'] == 150.0
        assert len(engine.session_orders) == 1
        mock_agents.propagate.assert_called_with('AAPL', '2024-01-15')

    @pytest.mark.parametrize("account_values,expected_values", [
        # Normal values
        ({'portfolio_value': 10000.0, 'cash': 2000.0}, {'account_value': 10000.0, 'cash': 2000.0}),
        # None values should convert to 0.0
        ({'portfolio_value': None, 'cash': None}, {'account_value': 0.0, 'cash': 0.0}),
    ])
    def test_get_portfolio_summary(self, engine, mock_alpaca, account_values, expected_values):
        """Test portfolio summary with various account values."""
        # Update mock account with test values
        for key, value in account_values.items():
            setattr(mock_alpaca.get_account_info.return_value, key, value)
        
        setup_engine_components(engine, alpaca=mock_alpaca)
        
        summary = engine.get_portfolio_summary()
        
        for key, expected in expected_values.items():
            assert summary[key] == expected
        assert summary['positions_count'] == 1
        assert summary['paper_trading'] is True

    def test_get_portfolio_summary_failure(self, engine):
        """Test portfolio summary with API failure."""
        mock_alpaca = Mock()
        mock_alpaca.get_account_info.side_effect = Exception("API Error")
        setup_engine_components(engine, alpaca=mock_alpaca)
        
        with pytest.raises(PaperTradingError, match="Failed to get portfolio summary"):
            engine.get_portfolio_summary()

    @pytest.mark.parametrize("orders,expected_totals", [
        ([], (0, 0, 0)),  # (total, successful, failed)
        ([{'success': True}] * 3, (3, 3, 0)),
        ([{'success': True}, {'success': False}] * 2, (4, 2, 2)),
        ([{'success': True}] * 10, (10, 10, 0)),  # Test last_orders limit
    ])
    def test_get_session_summary(self, engine, mock_cost_tracker, mock_alpaca, 
                                orders, expected_totals):
        """Test session summary with various order scenarios."""
        setup_engine_components(engine, alpaca=mock_alpaca, tracker=mock_cost_tracker)
        engine.session_orders = orders
        
        summary = engine.get_session_summary()
        
        total, successful, failed = expected_totals
        assert summary['total_orders'] == total
        assert summary['successful_orders'] == successful
        assert summary['failed_orders'] == failed
        assert len(summary['last_orders']) == min(5, total)
        assert 'llm_costs' in summary
        assert 'portfolio' in summary

    def test_get_session_summary_error(self, engine):
        """Test session summary with component errors."""
        mock_tracker = Mock()
        mock_tracker.get_usage_summary.side_effect = Exception("Tracker error")
        setup_engine_components(engine, tracker=mock_tracker)
        
        summary = engine.get_session_summary()
        
        assert 'error' in summary
        assert summary['total_orders'] == 0


# ===== EXECUTOR TESTS =====

class TestPaperTradingExecutor:
    """Tests for PaperTradingExecutor class."""

    @pytest.mark.parametrize("config,expected_size", [
        ({'portfolio': {'position_size_pct': 0.15}}, 0.15),
        ({}, 0.10),  # Default
    ])
    def test_init(self, mock_alpaca, config, expected_size):
        """Test executor initialization."""
        with patch('papertrading.engine.TradingExecutor'):
            executor = PaperTradingExecutor(mock_alpaca, config)
            
            assert executor.alpaca == mock_alpaca
            assert executor.default_position_size == expected_size

    @pytest.mark.parametrize("action,expected_success,expected_msg_fragment", [
        (TradingAction.HOLD, True, "HOLD decision"),
        (TradingAction.BUY, True, "✅ BUY"),
        (TradingAction.SELL, True, "✅ SELL"),
    ])
    def test_execute_decision_actions(self, executor, mock_alpaca, action, 
                                    expected_success, expected_msg_fragment):
        """Test execution of different trading actions."""
        executor.executor.parse_llm_decision.return_value = create_mock_decision(action)
        
        success, message = executor.execute_decision(
            f"{action.value} signal", "AAPL", 150.0, datetime.now()
        )
        
        assert success == expected_success
        assert expected_msg_fragment in message

    @pytest.mark.parametrize("scenario,setup_func,expected_success,expected_msg", [
        ("insufficient_funds", 
         lambda e, a: setattr(a.get_account_info.return_value, 'buying_power', 50.0),
         False, "Insufficient buying power"),
        ("no_position", 
         lambda e, a: setattr(a, 'get_position', Mock(return_value=None)),
         False, "No position"),
        ("zero_quantity",
         lambda e, a: setattr(a.get_account_info.return_value, 'portfolio_value', 100.0),
         True, "no shares to trade"),
    ])
    def test_execute_decision_edge_cases(self, executor, mock_alpaca, scenario, 
                                       setup_func, expected_success, expected_msg):
        """Test edge cases in decision execution."""
        # Setup scenario
        setup_func(executor, mock_alpaca)
        
        # Configure decision based on scenario
        if scenario == "no_position":
            action = TradingAction.SELL
        else:
            action = TradingAction.BUY
            
        executor.executor.parse_llm_decision.return_value = create_mock_decision(action)
        
        success, message = executor.execute_decision(
            f"{action.value} signal", "AAPL", 150.0, datetime.now()
        )
        
        assert success == expected_success
        assert expected_msg in message

    @pytest.mark.parametrize("position_size,price,should_succeed,expected_fragment", [
        (0.001, 150.0, True, "no shares to trade"),  # Very small position results in 0 quantity
        (-0.1, 150.0, True, "no shares to trade"), 
        (0.10, 0.0, False, "Error executing decision"),  # Division by zero
        (0.10, 0.01, True, "✅ BUY"),  # Penny stock
        (1.0, 150.0, True, "✅ BUY"),  # 100% position
        (2.0, 150.0, True, "✅ BUY"),  # Over 100%
    ])
    def test_extreme_values(self, executor, mock_alpaca, position_size, price, should_succeed, expected_fragment):
        """Test handling of extreme position sizes and prices."""
        executor.executor.parse_llm_decision.return_value = create_mock_decision(
            TradingAction.BUY, position_size
        )
        
        success, message = executor.execute_decision(
            "BUY signal", "AAPL", price, datetime.now()
        )
        
        if should_succeed:
            assert success is True
        else:
            assert success is False
        assert expected_fragment in message

    def test_zero_position_size_behavior(self, executor, mock_alpaca):
        """Test that 0.0 position size uses default due to 'or' logic."""
        executor.executor.parse_llm_decision.return_value = create_mock_decision(
            TradingAction.BUY, 0.0  # This will use default_position_size due to 'or' logic
        )
        
        success, message = executor.execute_decision(
            "BUY signal", "AAPL", 150.0, datetime.now()
        )
        
        assert success is True
        assert "✅ BUY" in message  # Should execute with default position size

    @pytest.mark.parametrize("error_type,setup_func", [
        ("parse_error", lambda e: setattr(e.executor, 'parse_llm_decision', 
                                        Mock(side_effect=Exception("Parse failed")))),
        ("order_error", lambda e: setattr(e.alpaca, 'submit_market_order',
                                        Mock(side_effect=Exception("Order failed")))),
    ])
    def test_error_handling(self, executor, error_type, setup_func):
        """Test various error scenarios."""
        setup_func(executor)
        
        if error_type != "parse_error":
            executor.executor.parse_llm_decision.return_value = create_mock_decision(TradingAction.BUY)
        
        success, message = executor.execute_decision(
            "BUY signal", "AAPL", 150.0, datetime.now()
        )
        
        assert success is False
        assert "Error executing decision" in message

    def test_sell_partial_position(self, executor, mock_alpaca):
        """Test selling when position is smaller than calculated quantity."""
        # Mock small position
        mock_position = Mock()
        mock_position.qty = 5.0  # Small position
        mock_alpaca.get_position.return_value = mock_position
        
        executor.executor.parse_llm_decision.return_value = create_mock_decision(
            TradingAction.SELL, 0.20  # Want to sell more than available
        )
        
        success, message = executor.execute_decision(
            "SELL signal", "AAPL", 150.0, datetime.now()
        )
        
        assert success is True
        # Verify it sold only available quantity
        mock_alpaca.submit_market_order.assert_called_once()
        call_args = mock_alpaca.submit_market_order.call_args
        assert call_args[0][2] == 5.0  # Should sell exactly 5 shares

    def test_unknown_action(self, executor):
        """Test execution with unknown action."""
        # Create a mock decision with string action (invalid)
        mock_decision = Mock()
        mock_decision.action = "UNKNOWN"  # String instead of TradingAction enum
        mock_decision.position_size_pct = 0.10
        executor.executor.parse_llm_decision.return_value = mock_decision
        
        success, message = executor.execute_decision(
            "UNKNOWN", "AAPL", 150.0, datetime.now()
        )
        
        assert success is False
        assert "Error executing decision" in message


# ===== INTEGRATION TESTS =====

class TestIntegrationScenarios:
    """Integration tests for full workflow scenarios."""

    @pytest.fixture
    def full_engine(self, mock_config, mock_alpaca, mock_agents, mock_cost_tracker):
        """Engine with all components configured."""
        with patch('papertrading.engine.PaperTradingConfig', return_value=mock_config):
            engine = PaperTradingEngine()
            
            mock_executor = Mock()
            mock_executor.execute_decision.return_value = (True, "✅ BUY executed")
            
            setup_engine_components(engine, mock_alpaca, mock_agents, mock_cost_tracker, mock_executor)
            return engine

    def test_full_workflow(self, full_engine):
        """Test complete trading workflow."""
        results = [full_engine.execute_trade(ticker) for ticker in ['AAPL', 'GOOGL', 'MSFT']]
        
        assert all(r['success'] for r in results)
        assert len(full_engine.session_orders) == 3
        
        summary = full_engine.get_session_summary()
        assert summary['total_orders'] == 3
        assert summary['successful_orders'] == 3

    def test_mixed_outcomes(self, full_engine):
        """Test scenario with mixed success/failure."""
        # First trade succeeds
        result1 = full_engine.execute_trade('AAPL')
        assert result1['success'] is True
        
        # Second fails due to price error
        full_engine.alpaca_manager.get_current_price.side_effect = Exception("Price error")
        result2 = full_engine.execute_trade('GOOGL')
        assert result2['success'] is False
        
        # Third succeeds (reset error)
        full_engine.alpaca_manager.get_current_price.side_effect = None
        full_engine.alpaca_manager.get_current_price.return_value = 120.0
        result3 = full_engine.execute_trade('MSFT')
        assert result3['success'] is True
        
        # Only successful trades tracked
        assert len(full_engine.session_orders) == 2

    def test_error_recovery(self, full_engine):
        """Test error recovery patterns."""
        # Agent failure -> HOLD recovery
        full_engine.trading_agents.propagate.side_effect = Exception("Agent error")
        result1 = full_engine.execute_trade('AAPL')
        assert result1['success'] is True  # Should recover with HOLD
        
        # Executor failure
        full_engine.trading_agents.propagate.side_effect = None
        full_engine.executor.execute_decision.side_effect = Exception("Executor error")
        result2 = full_engine.execute_trade('GOOGL')
        assert result2['success'] is False