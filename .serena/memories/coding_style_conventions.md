# Coding Style and Conventions

## Code Style Standards

### Python Style Guide
- **Formatter**: Black (automatic code formatting)
- **Linter**: Flake8 (PEP 8 compliance and code quality)
- **Type Checker**: MyPy (static type checking)
- **Python Version**: 3.12+ (supports 3.10+)

### Documentation Standards
- **Module Docstrings**: Triple-quoted strings at module level
- **Function Docstrings**: Clear purpose and parameter descriptions
- **Class Docstrings**: Purpose and usage examples
- **Comments**: Inline comments for complex logic

### Example Code Style (from codebase):

#### Module-Level Documentation
```python
"""
Papertrading module for showmethemoney trading framework.

This module provides real-time paper trading functionality using Alpaca's
paper trading API, allowing users to connect their own accounts and execute
live trades based on LLM agent decisions.
"""
```

#### Function Documentation
```python
def load_env_file(env_path):
    """Load environment variables from .env file."""
    if not env_path.exists():
        return False
    # Implementation...
```

#### Import Organization
```python
#!/usr/bin/env python3
"""Script description"""

import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch
from typing import Dict, Any

from project_module.submodule import SpecificClass
from constants import TradingAction, RequestType
```

### Error Handling Patterns
- **Exception Classes**: Custom exceptions for domain-specific errors
- **Try-Catch Blocks**: Graceful error handling with informative messages
- **Logging**: Structured logging with appropriate levels

#### Example Exception Handling
```python
try:
    with open(env_file, 'r') as f:
        # Process file...
    return True
except Exception as e:
    print(f"Warning: Error loading .env file: {e}")
    return False
```

### Type Hints
- **Function Parameters**: Type annotations for all parameters
- **Return Types**: Explicit return type annotations
- **Complex Types**: Use typing module for Dict, Any, etc.

#### Example Type Annotations
```python
from typing import Dict, Any

def process_config(config: Dict[str, Any]) -> bool:
    """Process configuration dictionary."""
    return True
```

### Naming Conventions
- **Variables**: snake_case
- **Functions**: snake_case with descriptive names
- **Classes**: PascalCase
- **Constants**: UPPER_SNAKE_CASE
- **Private Methods**: Leading underscore _method_name
- **Module Names**: lowercase with underscores

### File Organization
- **Entry Points**: Executable scripts with `#!/usr/bin/env python3` shebang
- **Module Structure**: Clear separation of concerns
- **Import Order**: Standard library, third-party, local imports
- **Class Organization**: Public methods first, private methods last

### Testing Conventions
- **Test Files**: `test_*.py` naming pattern
- **Test Classes**: Descriptive test class names
- **Fixtures**: pytest fixtures for reusable test components
- **Mocking**: unittest.mock for external dependencies
- **Test Documentation**: Clear test purpose and expected behavior

#### Example Test Structure
```python
@pytest.fixture
def mock_config():
    """Standard mock configuration."""
    config = Mock()
    config.get_logging_level.return_value = 'INFO'
    return config

def test_engine_initialization(mock_config):
    """Test that engine initializes correctly with valid config."""
    # Test implementation...
```

### Project-Specific Patterns
- **Environment Loading**: Consistent .env file handling across modules
- **API Key Validation**: Standard pattern for checking required keys
- **Command Execution**: Subprocess wrapper with error handling
- **Configuration Management**: Centralized config with validation