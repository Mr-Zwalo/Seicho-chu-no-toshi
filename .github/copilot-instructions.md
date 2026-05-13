# Ichimoku Trading Bot - Copilot Instructions

This workspace contains a production-ready cryptocurrency trading bot using the Ichimoku Cloud indicator.

## Project Type
Python-based crypto trading bot with CCXT exchange integration, Ichimoku technical analysis, and comprehensive risk management.

## Key Technologies
- **Python 3.9+**: Core language
- **CCXT**: Multi-exchange API wrapper
- **Pandas-TA**: Technical indicators
- **Async/Await**: Non-blocking operations
- **Pydantic**: Configuration validation

## Security Architecture
- Encrypted credential storage
- Environment variable isolation (.env)
- Rate limiting on API calls
- Secure logging (no sensitive data exposure)
- Paper trading mode for risk-free testing
- Position sizing and daily loss limits

## Project Structure
```
trading-bot/
├── src/
│   ├── exchange/connector.py    # CCXT wrapper with rate limiting
│   ├── indicators/ichimoku.py   # Ichimoku implementation
│   ├── strategy/                # Trading logic (Phase 3)
│   ├── risk/management.py       # Position sizing & risk controls
│   └── utils/                   # Config, logging, encryption
├── config/                      # Strategy parameters
├── tests/                       # Unit tests
└── logs/                        # Trade logs (gitignored)
```

## Implementation Phases

### Phase 1: ✅ Complete
- Project structure with security best practices
- CCXT exchange connector with rate limiting
- Configuration management (pydantic + .env)
- Secure logging with credential filtering
- Risk management framework

### Phase 2: ✅ Complete
- Ichimoku indicator implementation
  - Tenkan-sen, Kijun-sen, Senkou Spans, Chikou Span
  - Cloud visualization support
- Signal generation (STRONG_BUY, BUY, NEUTRAL, SELL, STRONG_SELL)
- Support/resistance level calculation

### Phase 3: 🔄 In Progress
- Trading engine integration
- Order execution (market and limit orders)
- Position management
- Paper trading simulation
- Live trading with safety limits

### Phase 4: ⏳ Future
- Monitoring dashboard
- Alert system (email, SMS)
- Docker containerization
- Advanced backtesting

## South Africa-Specific Notes
- Supported exchanges: Luno, Valr, Ice3x, Bybit, Kraken
- Tax implications: Capital gains tax applies (SARS reporting required)
- FAIS Act compliance may apply for fund management

## Development Guidelines
1. **Security First**: Never commit .env, API keys, or credentials
2. **Test Everything**: Use paper trading mode extensively
3. **Log Safely**: Implement credential filtering in logs
4. **Rate Limit**: Respect exchange limits
5. **Risk Management**: Always use position limits and stop-losses

## Common Tasks
- **Configure Exchange**: Edit .env with API credentials
- **Start Paper Trading**: `python main.py --paper`
- **Run Tests**: `pytest tests/ -v`
- **View Logs**: `tail -f logs/trading_bot.log`
- **Test Ichimoku**: Run Ichimoku tests to verify calculations

## Code Quality Standards
- Black for code formatting
- Flake8 for linting
- Type hints throughout
- Comprehensive docstrings
- Unit tests for all components
