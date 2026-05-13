# FXpro Integration Setup - Step-by-Step Guide

## Prerequisites
1. FXpro account with trading access
2. MetaTrader5 desktop platform installed on your machine
3. MetaTrader5 Python module installed (`pip install MetaTrader5`)
4. Python 3.9+ environment

## Step 1: Verify MetaTrader5 Installation
```bash
python -c "import MetaTrader5; print(f'MT5 Version: {MetaTrader5.version()}')"
```

If successful, you'll see the MT5 version. Otherwise, install it:
```bash
pip install MetaTrader5
```

## Step 2: Open MetaTrader5 and Connect to FXpro
1. Launch MetaTrader5 desktop application
2. Log in with your FXpro account credentials
3. Verify the account number (visible at top of MT5 window)
4. Leave MT5 running in the background

## Step 3: Create a Trading Bot with MT5 Connector

### Option A: Use MT5 for FXpro Trading Only
```python
from src.strategy.bot import TradingBot
from src.utils.config import Settings

# Initialize bot with MT5 for FXpro
settings = Settings()  # Load your existing settings
bot = TradingBot(
    settings=settings,
    use_mt5=True,
    mt5_account=YOUR_FXPRO_ACCOUNT_NUMBER  # Replace with your MT5 account number
)

# Run trading cycle
result = await bot.run_trading_cycle()
```

### Option B: Use CCXT for Crypto, MT5 for FXpro (Multi-Asset)
```python
# For crypto trading:
crypto_bot = TradingBot(
    settings=settings,
    use_mt5=False  # Uses default CCXT connector
)

# For FXpro trading (forex/stocks):
fxpro_bot = TradingBot(
    settings=settings,
    use_mt5=True,
    mt5_account=YOUR_FXPRO_ACCOUNT_NUMBER
)

# Run both simultaneously
await asyncio.gather(
    crypto_bot.run_trading_cycle(),
    fxpro_bot.run_trading_cycle()
)
```

## Step 4: Configure Trading Symbols

### For FXpro (MetaTrader5):
FXpro symbols are the standard MT5 format:
- Forex: `EURUSD`, `GBPUSD`, `USDJPY`, etc.
- Stocks: `AAPL`, `MSFT`, `GOOGL`, etc.
- Commodities: `XAUUSD` (Gold), `XBRUSD` (Oil), etc.

Update your config:
```python
settings.trading_pair = "EURUSD"  # For forex
# OR
settings.trading_pair = "AAPL"  # For stocks
```

### For CCXT (Crypto):
```python
settings.trading_pair = "BTC/USDT"  # Crypto pairs
```

## Step 5: Verify Connection

```python
from src.exchange.mt5_connector import MetaTrader5Connector

connector = MetaTrader5Connector(account_number=YOUR_ACCOUNT_NUMBER)

# Test connection
account_info = connector.get_account_info()
print(f"Connected to FXpro account: {account_info}")

# Test data fetching
ohlcv = connector.get_ohlcv("EURUSD", "1H", limit=10)
print(f"Retrieved {len(ohlcv)} candles for EURUSD")

# Disconnect when done
connector.disconnect()
```

## Step 6: Run Trading Bot with FXpro

### Paper Trading (Recommended for Testing)
```bash
python main.py --paper --fxpro
```

### Live Trading (Use with Caution!)
```bash
python main.py --live --fxpro
```

## Available MT5 Methods

The MT5 connector provides these methods:

| Method | Purpose |
|--------|---------|
| `get_account_info()` | Get account balance, equity, margin info |
| `get_ohlcv(symbol, timeframe, limit)` | Fetch OHLC candles |
| `get_current_price(symbol)` | Get current bid/ask quotes |
| `place_order(symbol, side, amount, price, stop_loss, take_profit)` | Place market/limit order |
| `get_positions()` | List all open positions |
| `close_position(ticket, symbol, volume)` | Close a position |
| `disconnect()` | Close MT5 connection |

## Supported Timeframes

| String | MT5 Constant | Period |
|--------|-------------|--------|
| "1M" | TIMEFRAME_M1 | 1 minute |
| "5M" | TIMEFRAME_M5 | 5 minutes |
| "15M" | TIMEFRAME_M15 | 15 minutes |
| "1H" | TIMEFRAME_H1 | 1 hour |
| "4H" | TIMEFRAME_H4 | 4 hours |
| "1D" | TIMEFRAME_D1 | 1 day |
| "1W" | TIMEFRAME_W1 | 1 week |
| "1MN" | TIMEFRAME_MN1 | 1 month |

## Troubleshooting

### "Connection failed - ensure MT5 is running"
- [ ] MetaTrader5 desktop application must be open
- [ ] Account must be logged in
- [ ] Check network connection

### "Symbol not found"
- [ ] Verify symbol name (case-sensitive)
- [ ] Check if symbol is available for your account
- [ ] Try a major pair like EURUSD first

### "Insufficient margin"
- [ ] Check account balance with `get_account_info()`
- [ ] Reduce position size
- [ ] Check leverage settings in MT5

### "Order rejected"
- [ ] Verify trading hours (market may be closed)
- [ ] Check order parameters (price, volume, etc.)
- [ ] Ensure sufficient balance and margin
- [ ] Check for pending orders (MT5 may reject new order if too many pending)

## Multi-Asset Trading Example

```python
import asyncio
from src.strategy.bot import TradingBot
from src.utils.config import Settings

async def run_multi_asset_trading():
    """Trade crypto on Binance + forex on FXpro simultaneously"""
    
    settings = Settings()
    
    # Crypto bot (CCXT)
    crypto_settings = Settings()
    crypto_settings.trading_pair = "BTC/USDT"
    crypto_settings.exchange_name = "binance"
    crypto_bot = TradingBot(settings=crypto_settings, use_mt5=False)
    
    # Forex bot (MT5)
    fxpro_settings = Settings()
    fxpro_settings.trading_pair = "EURUSD"
    fxpro_bot = TradingBot(
        settings=fxpro_settings,
        use_mt5=True,
        mt5_account=YOUR_FXPRO_ACCOUNT_NUMBER
    )
    
    # Run both bots concurrently
    try:
        await asyncio.gather(
            crypto_bot.run_continuous(interval_seconds=60),
            fxpro_bot.run_continuous(interval_seconds=60)
        )
    except KeyboardInterrupt:
        print("Stopping all trading bots...")

if __name__ == "__main__":
    asyncio.run(run_multi_asset_trading())
```

## Security Notes

1. Never commit your account number or API keys to version control
2. Keep MT5 window minimized to prevent unauthorized access
3. Use strong passwords for FXpro account
4. Monitor trading logs for unauthorized activity
5. Set daily loss limits in risk management settings
6. Always use paper trading mode before live trading
7. Test bot thoroughly with small position sizes first

## Testing Checklist

- [ ] MT5 connection established
- [ ] Account info retrieved successfully
- [ ] OHLC data fetching works
- [ ] Signal generation working
- [ ] Paper trading orders execute
- [ ] Positions open/close correctly
- [ ] Risk management rules applied
- [ ] Logs show expected behavior
- [ ] No errors in console/logs

## Next Steps

1. Test with paper trading on 1 forex pair
2. Verify signal generation accuracy
3. Monitor 24+ hours of trading
4. Review trade history and P&L
5. Adjust risk settings if needed
6. Enable live trading with small position sizes
7. Scale up positions as confidence grows

## Support Resources

- **MT5 Documentation**: https://www.metatrader5.com/en/help
- **FXpro Support**: https://www.fxpro.com/support
- **MetaTrader5 Python Docs**: https://www.mql5.com/en/docs/integration/python_metatrader5
- **Bot Documentation**: See `README.md` and `FXPRO_NO_API_SOLUTION.md`

---

**Last Updated:** 2024
**Version:** 1.0
