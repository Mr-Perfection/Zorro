# API Keys and Configuration Guide

## Required API Keys

### Essential Keys (Required for Basic Functionality)
1. **FINNHUB_API_KEY**
   - **Purpose**: Real-time and historical financial market data
   - **Get Key**: https://finnhub.io/
   - **Free Tier**: Available with rate limits
   - **Usage**: Market data, price feeds, company information

2. **OPENAI_API_KEY**
   - **Purpose**: LLM agent reasoning and decision-making
   - **Get Key**: https://platform.openai.com/api-keys
   - **Cost**: Pay-per-use pricing
   - **Usage**: Core agent intelligence, analysis, trading decisions

### Optional API Keys (Enhanced Functionality)

3. **ANTHROPIC_API_KEY**
   - **Purpose**: Alternative LLM provider (Claude models)
   - **Get Key**: https://console.anthropic.com/
   - **Usage**: Alternative to OpenAI for agent reasoning

4. **GOOGLE_API_KEY**
   - **Purpose**: Gemini model access
   - **Get Key**: https://ai.google.dev/
   - **Usage**: Another LLM alternative

5. **ALPACA_API_KEY & ALPACA_SECRET_KEY**
   - **Purpose**: Paper trading and live trading capabilities
   - **Get Key**: https://alpaca.markets/
   - **Free Tier**: Paper trading available
   - **Usage**: Execute actual trades based on agent decisions

6. **Reddit API Credentials** (For Sentiment Analysis)
   - **REDDIT_CLIENT_ID**: Reddit app client ID
   - **REDDIT_CLIENT_SECRET**: Reddit app secret
   - **REDDIT_USER_AGENT**: Custom user agent string
   - **Get Keys**: https://www.reddit.com/prefs/apps
   - **Usage**: Social sentiment analysis for trading decisions

## Configuration Setup

### Environment File Setup
1. **Copy Template**: `cp .env.example .env`
2. **Edit Configuration**: Open `.env` in your editor
3. **Add Your Keys**: Replace placeholder values with actual API keys

### Example .env File
```bash
# Required Keys
FINNHUB_API_KEY=your_actual_finnhub_key_here
OPENAI_API_KEY=sk-your_actual_openai_key_here

# Optional Keys
ANTHROPIC_API_KEY=your_anthropic_key_here
GOOGLE_API_KEY=your_google_key_here

# Trading Keys (for paper/live trading)
ALPACA_API_KEY=your_alpaca_key_here
ALPACA_SECRET_KEY=your_alpaca_secret_here

# Reddit Sentiment Analysis
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=your_app_name/1.0

# Custom Results Directory
TRADINGAGENTS_RESULTS_DIR=/Users/stephenlee/showmethemoney
```

## API Key Validation

### Automatic Validation
The system automatically validates API keys when you run:
- `python setup.py` - Checks all configured keys
- `python run_trading.py` - Validates required keys before execution

### Manual Validation
```bash
# Check which keys are configured
python -c "
import os
from pathlib import Path
from run_trading import load_env_file, check_api_keys
load_env_file()
configured, missing = check_api_keys()
print(f'Configured: {configured}')
print(f'Missing: {missing}')
"
```

## Security Best Practices

### API Key Security
1. **Never Commit Keys**: Ensure `.env` is in `.gitignore`
2. **Use Environment Variables**: Load keys from `.env` file only
3. **Rotate Keys Regularly**: Especially if you suspect compromise
4. **Limit Permissions**: Use read-only keys where possible
5. **Monitor Usage**: Track API usage for unusual activity

### Configuration File Permissions
```bash
# Secure your .env file (macOS/Linux)
chmod 600 .env
```

## API Usage and Costs

### Cost Estimates (Approximate)
- **FinnHub**: Free tier available, paid tiers from $10/month
- **OpenAI**: ~$0.002 per 1K tokens (GPT-4), varies by model
- **Anthropic**: ~$0.008 per 1K tokens (Claude), varies by model
- **Google**: Free tier available, paid usage varies
- **Alpaca**: Free paper trading, live trading fees apply
- **Reddit**: Free with rate limits

### Usage Optimization
- **Caching**: TradingAgents caches data to reduce API calls
- **Rate Limiting**: Built-in rate limiting to stay within quotas
- **Model Selection**: Configure cheaper models for non-critical agents
- **Batch Processing**: Optimize API calls through batching

## Troubleshooting API Issues

### Common Problems and Solutions

#### "Missing API Key" Errors
1. Check `.env` file exists and has correct keys
2. Verify no typos in environment variable names
3. Ensure no spaces around the `=` in `.env` entries
4. Check that keys don't start with placeholder text like "your_"

#### "Invalid API Key" Errors
1. Verify key is correct by testing in API provider's interface
2. Check key hasn't expired or been revoked
3. Ensure key has correct permissions for the operations
4. Try regenerating the key if issues persist

#### Rate Limiting Issues
1. Monitor API usage in provider dashboards
2. Implement delays between API calls if needed
3. Consider upgrading to higher-tier plans
4. Use caching to reduce redundant API calls

#### Network/Connection Issues
1. Check internet connectivity
2. Verify API endpoints are accessible
3. Check for firewall or proxy issues
4. Test with different network connections

### Debug API Configuration
```bash
# Test API connectivity (example for FinnHub)
python -c "
import os
import requests
from run_trading import load_env_file
load_env_file()
key = os.getenv('FINNHUB_API_KEY')
if key:
    response = requests.get(f'https://finnhub.io/api/v1/quote?symbol=AAPL&token={key}')
    print('FinnHub API Test:', response.status_code)
else:
    print('FINNHUB_API_KEY not found')
"
```