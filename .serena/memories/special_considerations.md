# Special Considerations and Guidelines

## Architecture-Specific Considerations

### Apple Silicon (M1/M2/M3) Compatibility
- **Architecture Issues**: Some Python packages may have x86_64 vs arm64 compatibility issues
- **Rosetta Emulation**: If running under Rosetta, prefix commands with `arch -x86_64`
- **Example**: `arch -x86_64 python run_trading.py`
- **UV Package Manager**: UV handles architecture-specific installations automatically
- **Recommendation**: Use native arm64 Python when possible for better performance

### macOS/Darwin System Commands
The project runs on Darwin systems, so use macOS-specific commands:
- **File Listing**: `ls -la` (standard Unix)
- **Process Management**: `ps aux | grep python`
- **Find Files**: `find . -name "*.py" -type f`
- **Text Search**: `grep -r "search_term" .` or `rg "search_term"` (if ripgrep installed)

## Git Submodule Management

### TradingAgents Submodule
- **Type**: Private Git submodule
- **Location**: `backend/TradingAgents/`
- **Critical**: Always run `python setup.py` after cloning or pulling
- **Updates**: Submodule updates require explicit commit to main repository

### Submodule Workflow
```bash
# After cloning
git clone --recursive https://github.com/your-username/showmethemoney.git

# If already cloned without --recursive
git submodule update --init --recursive

# To update submodule to latest
cd TradingAgents
git pull origin main
cd ..
git add TradingAgents
git commit -m "Update TradingAgents submodule"
```

## Development Workflow Patterns

### Plan-First Development (per CLAUDE.md)
1. **Always Plan Mode**: Start with planning before implementation
2. **Document Plans**: Write plans to `.claude/tasks/TASK_NAME.md`
3. **Get Approval**: Ask for plan review before proceeding with implementation
4. **Update as You Go**: Update plans with detailed change descriptions
5. **Think MVP**: Don't over-plan, focus on minimum viable implementation

### Research Requirements
- **External Knowledge**: Use Task tool for research if unfamiliar packages needed  
- **Latest Information**: Research current best practices for new integrations
- **Package Compatibility**: Verify new packages work with existing stack

## Code Quality Standards

### Refactoring Philosophy
- **Always Refactor**: Write clean and maintainable code
- **Technical Debt**: Address code quality issues as you encounter them
- **Consistent Patterns**: Follow existing patterns in the codebase
- **Documentation**: Update documentation when changing functionality

### Error Handling Patterns
- **Graceful Degradation**: Handle API failures gracefully
- **Informative Messages**: Provide clear error messages with context
- **Logging**: Use appropriate logging levels (INFO, WARNING, ERROR)
- **Recovery**: Implement recovery strategies where possible

## Testing Philosophy

### Test Coverage Expectations
- **Unit Tests**: Comprehensive coverage for core functionality
- **Mock External APIs**: Never make real API calls in tests
- **Edge Cases**: Test boundary conditions and error scenarios
- **Integration Tests**: Test component interactions

### Test Data Management
- **Mock Data**: Use realistic but safe mock data
- **Fixtures**: Reusable test fixtures for common scenarios
- **Isolation**: Tests should not depend on external state
- **Cleanup**: Proper teardown to avoid test pollution

## Performance Considerations

### API Rate Limiting
- **Built-in Limits**: TradingAgents has built-in rate limiting
- **Caching Strategy**: Aggressive caching to reduce API calls
- **Batch Operations**: Group API calls where possible
- **Fallback Strategies**: Handle rate limit exceeded gracefully

### Resource Management
- **Memory Usage**: Be mindful of large datasets in backtesting
- **File I/O**: Efficient file handling for logs and reports
- **Process Management**: Clean subprocess execution
- **Concurrent Operations**: Use appropriate concurrency patterns

## Security Guidelines

### API Key Management
- **Environment Variables Only**: Never hardcode API keys
- **File Permissions**: Secure `.env` file permissions (`chmod 600`)
- **Version Control**: Ensure `.env` never gets committed
- **Key Rotation**: Implement regular key rotation strategy

### Data Handling
- **Sensitive Data**: Be careful with financial data logging
- **PII Protection**: Avoid logging personally identifiable information
- **Audit Trails**: Maintain appropriate audit trails for trading decisions
- **Compliance**: Consider regulatory requirements for financial data

## Debugging Strategies

### Common Debug Scenarios
- **Import Issues**: Usually TradingAgents submodule not initialized
- **API Failures**: Check API key configuration and network connectivity
- **Trading Errors**: Verify market hours and position sizing
- **Configuration Issues**: Validate YAML and environment file syntax

### Debug Tools and Techniques
- **Verbose Logging**: Use debug=True in engine initialization
- **API Testing**: Test individual API connections separately
- **Mock Testing**: Use mocks to isolate issues
- **Step-by-Step**: Break complex operations into smaller testable units

## Integration Patterns

### TradingAgents Integration
- **Configuration Loading**: Use default_config.py patterns
- **Agent Orchestration**: Follow trading_graph.py workflow
- **Result Handling**: Respect existing result storage patterns
- **CLI Integration**: Maintain Rich library UI patterns

### External API Integration
- **Error Handling**: Consistent error handling across all APIs
- **Response Validation**: Validate API responses before processing
- **Timeout Management**: Appropriate timeouts for all external calls
- **Retry Logic**: Implement exponential backoff for transient failures

## Documentation Maintenance

### Keep Updated
- **README.md**: Update for new features or changed usage
- **CLAUDE.md**: Update for workflow changes
- **Docstrings**: Keep function/class documentation current
- **Comments**: Update inline comments when logic changes

### Documentation Standards
- **Clear Examples**: Provide working code examples
- **Complete Coverage**: Document all public interfaces
- **Usage Patterns**: Show typical usage scenarios
- **Troubleshooting**: Include common issues and solutions