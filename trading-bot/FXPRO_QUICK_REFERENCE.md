# FXpro Quick Reference Card

## Installation & Setup

```bash
# 1. Install MetaTrader5 Python module
pip install MetaTrader5

# 2. Verify installation
python -c "import MetaTrader5; print('Installed')"
```

## Quick Tests

```bash
# Test MT5 connector
python -c "
from src.exchange.mt5_connector import MetaTrader5Connector
c = MetaTrader5Connector(YOUR_ACCOUNT_NUMBER)
print('Connected:', c.get_account_info())
c.disconnect()
"

# Run full integration test
python test_fxpro_integration.py

# Test TradingBot import
python -c "from src.strategy.bot import TradingBot; print('OK')"
```

## Basic Trading Bot

```python
# Create bot with FXpro
from src.strategy.bot import TradingBot
from src.utils.config import Settings

settings = Settings()
settings.trading_pair = "EURUSD"

bot = TradingBot(
    settings=settings,
    use_mt5=True,
    mt5_account=YOUR_ACCOUNT_NUMBER
)

# Run single cycle
result = await bot.run_trading_cycle()

# Run continuously
await bot.run_continuous(interval_seconds=60)
```

## Supported Symbols

### Major Forex Pairs
```
EURUSD  GBPUSD  USDJPY  USDCAD  AUDUSD  NZDUSD
EURJPY  EURGBP  GBPJPY  CHFJPY  EURAUD  EURCAD
```

### Stocks
```
AAPL    MSFT    GOOGL   AMZN    TSLA    FB
NVDA    META    NFLX    DIS     INTC    AMD
```

### Indices
```
SPX500  US100   US30    EUX     UK100   JPN225
```

### Commodities
```
XAUUSD  XAGUSD  XBRUSD  XNGUSD  WHEAT   CORN
```

## Configuration

```python
# Ichimoku periods
settings.tenkan_period = 9      # Default
settings.kijun_period = 26      # Default
settings.senkou_span_b_period = 52  # Default
settings.chikou_period = 26     # Default

# Risk management
settings.position_size_percent = 2.0    # 2% risk per trade
settings.max_daily_loss_percent = 5.0   # Max 5% daily loss

# Trading
settings.trading_pair = "EURUSD"        # Symbol
settings.timeframe = "1H"               # 1H, 4H, 1D, etc.
settings.paper_trading = True           # Paper vs live
```

## Connector Methods

```python
# MT5 Connector
from src.exchange.mt5_connector import MetaTrader5Connector

connector = MetaTrader5Connector(account_number=YOUR_ACCOUNT)

# Account info
info = connector.get_account_info()
# Returns: balance, equity, margin, margin_free, etc.

# Get OHLC data
ohlcv = connector.get_ohlcv("EURUSD", "1H", limit=100)
# Returns: [[time, open, high, low, close, volume], ...]

# Current price
price = connector.get_current_price("EURUSD")
# Returns: {bid, ask}

# Place order
order = connector.place_order(
    symbol="EURUSD",
    side="buy",  # or "sell"
    amount=1.0,
    price=1.0950,  # optional
    stop_loss=1.0900,
    take_profit=1.1000
)

# Get positions
positions = connector.get_positions()

# Close position
result = connector.close_position(
    ticket=12345,
    symbol="EURUSD",
    volume=1.0
)

# Disconnect
connector.disconnect()
```

## TradingBot Methods

```python
from src.strategy.bot import TradingBot

bot = TradingBot(settings, use_mt5=True, mt5_account=ACCOUNT)

# Single trading cycle
result = await bot.run_trading_cycle()

# Continuous trading
await bot.run_continuous(
    interval_seconds=60,  # Cycle every 60 seconds
    max_cycles=100        # Max 100 cycles
)

# Manual signal analysis
analysis = await bot.analyze_signal()
# Returns: timestamp, symbol, price, ichimoku, sentiment, etc.

# Execute trade
order_id = await bot.execute_trade(analysis)

# Manage positions
positions = await bot.manage_positions(analysis)

# Export trades
filepath = bot.export_trade_history("trades.csv")
```

## Ichimoku Signals

```
STRONG_BUY  - Ichimoku 80%+ + Sentiment boost
BUY         - Ichimoku 60%+ + Sentiment boost
NEUTRAL     - No clear trend
SELL        - Ichimoku -60%+ + Sentiment boost
STRONG_SELL - Ichimoku -80%+ + Sentiment boost
```

## Risk Management

```python
# Get portfolio stats
stats = bot.risk_manager.get_portfolio_stats()
# Returns: balance, equity, positions, daily_trades, drawdown, etc.

# Check if can open position
can_trade, reason = bot.risk_manager.can_open_position("EURUSD")

# Calculate position size
size = bot.risk_manager.calculate_position_size(
    symbol="EURUSD",
    entry_price=1.0950,
    stop_loss=1.0900
)

# Calculate S/L and T/P
sl, tp = bot.risk_manager.calculate_stop_loss_take_profit(
    entry_price=1.0950,
    side="buy",
    risk_reward_ratio=2.0  # 1:2 risk:reward
)

# Add position (done automatically by execute_trade)
position = Position(...)
added = bot.risk_manager.add_position(position)

# Close position
pnl = bot.risk_manager.close_position("EURUSD", current_price=1.1000)
```

## Logging

```bash
# View live logs
tail -f logs/trading_bot.log

# View recent logs
tail -100 logs/trading_bot.log

# Search logs
grep "EURUSD" logs/trading_bot.log
grep "ERROR" logs/trading_bot.log
grep "BUY SIGNAL" logs/trading_bot.log
```

## Common Workflows

### Workflow 1: Single Pair Trading
```python
settings.trading_pair = "EURUSD"
bot = TradingBot(settings, use_mt5=True, mt5_account=ACCOUNT)
await bot.run_continuous()
```

### Workflow 2: Multi-Pair Sequential
```python
for pair in ["EURUSD", "GBPUSD", "USDJPY"]:
    settings.trading_pair = pair
    bot = TradingBot(settings, use_mt5=True, mt5_account=ACCOUNT)
    await bot.run_trading_cycle()
```

### Workflow 3: Multi-Asset Concurrent
```python
crypto_bot = TradingBot(crypto_settings, use_mt5=False)
forex_bot = TradingBot(forex_settings, use_mt5=True, mt5_account=ACCOUNT)

await asyncio.gather(
    crypto_bot.run_continuous(),
    forex_bot.run_continuous()
)
```

## Timeframes

| Code | Timeframe |
|------|-----------|
| "1M"  | 1 minute |
| "5M"  | 5 minutes |
| "15M" | 15 minutes |
| "1H"  | 1 hour |
| "4H"  | 4 hours |
| "1D"  | 1 day |
| "1W"  | 1 week |
| "1MN" | 1 month |

## Troubleshooting

```bash
# Check if MetaTrader5 is installed
python -c "import MetaTrader5; print('OK')"

# Test MT5 connection
python -c "
from src.exchange.mt5_connector import MetaTrader5Connector
try:
    c = MetaTrader5Connector(12345678)  # Use your account
    print('Connected:', c.get_account_info())
except Exception as e:
    print('Error:', e)
"

# Check logs for errors
grep "ERROR\|FAIL" logs/trading_bot.log

# Verify symbol availability
python -c "
from src.exchange.mt5_connector import MetaTrader5Connector
c = MetaTrader5Connector(YOUR_ACCOUNT)
price = c.get_current_price('EURUSD')
print('EURUSD available:', price)
c.disconnect()
"
```

## File Locations

```
src/exchange/mt5_connector.py    - MT5 connector implementation
src/strategy/bot.py               - TradingBot main class
src/indicators/ichimoku.py        - Ichimoku indicator
src/risk/management.py            - Risk management
src/utils/logger.py               - Logging setup
src/utils/config.py               - Configuration

test_fxpro_integration.py         - Integration test suite

FXPRO_SETUP_STEPS.md             - Setup guide
FXPRO_INTEGRATION_COMPLETE.md    - Overview
FXPRO_DOCUMENTATION_INDEX.md     - Documentation index
IMPLEMENTATION_SUMMARY.md         - This summary

logs/trading_bot.log              - Trading logs
```

## Important Notes

1. **MetaTrader5 must be running** for MT5 connector to work
2. **Account number required** - visible in MT5 window top
3. **Paper trading first** - always test before live trading
4. **Risk management is important** - set position limits
5. **Monitor logs** - check for errors and warnings
6. **Signal strength matters** - only trade signals 60%+ strength
7. **Market hours matter** - some instruments trade 24/5, others have limited hours

## Getting Help

1. **Check documentation**: `FXPRO_SETUP_STEPS.md`
2. **Run tests**: `python test_fxpro_integration.py`
3. **Review logs**: `logs/trading_bot.log`
4. **FXpro support**: https://www.fxpro.com/support
5. **MetaTrader5 help**: https://www.metatrader5.com/en/help

## Version Info

- MetaTrader5 Python: Latest (installed via pip)
- Python: 3.9+
- Bot Version: 1.0
- Implementation Date: December 2024

---

**Keep this card handy for quick reference!**
