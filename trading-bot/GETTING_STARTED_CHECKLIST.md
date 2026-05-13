# FXpro Integration - Getting Started Checklist

Complete these items in order. Estimated time: 1-2 hours total.

---

## PRE-SETUP (5 minutes)

- [ ] Read this checklist
- [ ] Read `FXPRO_INTEGRATION_COMPLETE.md` (5-minute overview)
- [ ] Gather your FXpro account details

---

## STEP 1: Install MetaTrader5 (10 minutes)

### 1.1 Install Python Module
```bash
pip install MetaTrader5
```
- [ ] Command executed without errors
- [ ] Verify: `python -c "import MetaTrader5; print('OK')"`

### 1.2 Install MetaTrader5 Desktop Application (if not already installed)
- [ ] Download from https://www.metatrader5.com/en/download
- [ ] Install to default location
- [ ] Desktop application ready

---

## STEP 2: FXpro Account Setup (10 minutes)

### 2.1 Launch MetaTrader5
- [ ] Open MetaTrader5 desktop app
- [ ] App is running (check Windows taskbar)

### 2.2 Log In to FXpro
- [ ] Click on "Login" or "Sign in"
- [ ] Enter your FXpro credentials
- [ ] Account is now logged in
- [ ] Account number is visible at the top of MT5 window
- [ ] **Write down account number here:** `__________514051731_______`

### 2.3 Verify Account
- [ ] Account shows balance
- [ ] Account shows equity
- [ ] No errors or warnings
- [ ] Keep MT5 running in background

---

## STEP 3: Verify Bot Code (5 minutes)

### 3.1 Check Files Exist
```bash
# From your trading-bot directory
ls src/exchange/mt5_connector.py
ls src/strategy/bot.py
ls test_fxpro_integration.py
```
- [ ] MT5 connector file exists (11,715 bytes)
- [ ] Bot file exists (17,724 bytes)
- [ ] Test file exists (7,620 bytes)

### 3.2 Test Imports
```bash
python -c "
from src.exchange.mt5_connector import MetaTrader5Connector
from src.strategy.bot import TradingBot
from src.utils.config import Settings
print('All imports OK')
"
```
- [ ] All imports successful
- [ ] No errors displayed

---

## STEP 4: Run Integration Tests (10-15 minutes)

### 4.1 Run Test Suite
```bash
python test_fxpro_integration.py
```

### 4.2 Enter Your Account Number
When prompted:
```
Enter your FXpro MT5 account number: [TYPE YOUR ACCOUNT NUMBER HERE]
```
- [ ] Account number entered correctly

### 4.3 Wait for Tests to Complete
The test will:
- [ ] Test MT5 Connector connection
- [ ] Fetch account information
- [ ] Retrieve OHLC data (EURUSD)
- [ ] Get current prices
- [ ] Initialize TradingBot
- [ ] Run one trading cycle
- [ ] Test multi-asset setup

### 4.4 Review Test Results
Expected output:
```
[OK] MT5 Connector: PASSED
[OK] TradingBot MT5: PASSED
[OK] Multi-Asset Setup: PASSED
```

- [ ] All 3 tests show "PASSED"
- [ ] Connection to FXpro successful
- [ ] Data retrieval working
- [ ] TradingBot functional

**If tests fail:** See `FXPRO_SETUP_STEPS.md` troubleshooting section

---

## STEP 5: Manual Connection Test (5 minutes)

Test direct connection to your account:

```python
from src.exchange.mt5_connector import MetaTrader5Connector

# Replace with YOUR account number
connector = MetaTrader5Connector(account_number=YOUR_ACCOUNT_NUMBER)

# Get account info
account_info = connector.get_account_info()
print("Account Info:", account_info)

# Get price
price = connector.get_current_price("EURUSD")
print("EURUSD Price:", price)

# Disconnect
connector.disconnect()
print("Disconnected successfully")
```

- [ ] Account info retrieved successfully
- [ ] EURUSD price obtained
- [ ] Disconnection successful

---

## STEP 6: Configure Trading Settings (5 minutes)

### 6.1 Create Bot with Your Settings
Edit your code to use:
```python
from src.strategy.bot import TradingBot
from src.utils.config import Settings

settings = Settings()
settings.trading_pair = "EURUSD"         # Your chosen pair
settings.timeframe = "1H"                 # Your preferred timeframe
settings.position_size_percent = 2.0     # 2% risk per trade
settings.max_daily_loss_percent = 5.0    # 5% daily max loss
settings.paper_trading = True             # PAPER MODE FOR NOW

bot = TradingBot(
    settings=settings,
    use_mt5=True,
    mt5_account=YOUR_ACCOUNT_NUMBER       # Your account
)
```

- [ ] Settings created with your account number
- [ ] Trading pair selected (EURUSD recommended for testing)
- [ ] Paper trading mode enabled
- [ ] Risk settings reasonable

### 6.2 Choose Your Trading Pair

Recommended for testing (liquid, stable):
- [ ] EURUSD - Major forex pair
- [ ] GBPUSD - Major forex pair
- [ ] USDJPY - Major forex pair
- [ ] SPX500 - Stock index
- [ ] XAUUSD - Commodity (Gold)

Advanced options:
- [ ] Multiple pairs (see examples in documentation)
- [ ] Stocks (AAPL, MSFT, GOOGL, etc.)
- [ ] Commodities (Oil, Copper, etc.)

**My choice:** `_________________`

---

## STEP 7: Run First Trading Cycle (10 minutes)

### 7.1 Create Test Script
Create `test_fxpro_bot.py`:
```python
import asyncio
from src.strategy.bot import TradingBot
from src.utils.config import Settings

async def main():
    settings = Settings()
    settings.trading_pair = "EURUSD"
    settings.paper_trading = True
    
    bot = TradingBot(
        settings=settings,
        use_mt5=True,
        mt5_account=YOUR_ACCOUNT_NUMBER  # Replace
    )
    
    print("Running first trading cycle...")
    result = await bot.run_trading_cycle()
    
    print("\nResults:")
    print(f"Signal: {result['analysis']['validated_signal']['final_signal']}")
    print(f"Strength: {result['analysis']['validated_signal']['final_strength']:.0f}%")
    print(f"Portfolio Balance: ${result['portfolio_stats']['balance']:.2f}")
    print(f"Open Positions: {result['portfolio_stats']['open_positions']}")

if __name__ == "__main__":
    asyncio.run(main())
```

- [ ] Script created
- [ ] Account number filled in
- [ ] Ready to run

### 7.2 Run the Script
```bash
python test_fxpro_bot.py
```

Expected output:
```
Running first trading cycle...

Results:
Signal: BUY (or SELL, NEUTRAL, etc.)
Strength: XX%
Portfolio Balance: $10000.00
Open Positions: 0 (or 1 if trade executed)
```

- [ ] Script ran without errors
- [ ] Got signal analysis
- [ ] Got portfolio stats
- [ ] No connection errors

---

## STEP 8: Monitor Paper Trading (24+ hours)

### 8.1 Run Extended Trading
```python
import asyncio
from src.strategy.bot import TradingBot
from src.utils.config import Settings

async def main():
    settings = Settings()
    settings.trading_pair = "EURUSD"
    settings.paper_trading = True
    
    bot = TradingBot(
        settings=settings,
        use_mt5=True,
        mt5_account=YOUR_ACCOUNT_NUMBER
    )
    
    # Run for 1 hour (60 cycles of 60 seconds each)
    await bot.run_continuous(
        interval_seconds=60,
        max_cycles=60
    )

if __name__ == "__main__":
    asyncio.run(main())
```

- [ ] Script running
- [ ] Logs showing in console
- [ ] No errors appearing

### 8.2 Monitor Trading
- [ ] Check logs: `tail -f logs/trading_bot.log`
- [ ] Watch for signals: BUY, SELL, NEUTRAL
- [ ] Monitor positions opening/closing
- [ ] Check P&L (should be around 0 in paper trading initially)

### 8.3 Verify Signals
- [ ] Ichimoku signals generating
- [ ] Sentiment analysis running
- [ ] Risk management applied
- [ ] Positions managed correctly
- [ ] Stop-loss/take-profit working

---

## STEP 9: Review Results (optional - after 24 hours)

### 9.1 Export Trade History
```python
bot.export_trade_history("fxpro_trades.csv")
```

- [ ] Trade history exported
- [ ] CSV file created
- [ ] Can open in Excel

### 9.2 Analyze Performance
- [ ] Number of trades: `______`
- [ ] Win rate: `______`
- [ ] Total P&L: `______`
- [ ] Largest win: `______`
- [ ] Largest loss: `______`
- [ ] Average trade: `______`

---

## STEP 10: Enable Live Trading (OPTIONAL - DO THIS CAREFULLY)

### 10.1 Understand Risks
- [ ] You understand this trades real money
- [ ] You have reviewed all trades in paper mode
- [ ] You trust the signal generation
- [ ] You have sufficient capital
- [ ] You understand position sizing

### 10.2 Update Settings
Change one line:
```python
settings.paper_trading = False  # ENABLE LIVE TRADING
```

### 10.3 Start Small
- [ ] Use minimum position size
- [ ] Trade only one pair
- [ ] Monitor closely for 24+ hours
- [ ] Verify first live trade completes
- [ ] Check P&L matches expectations

### 10.4 Scale Up Gradually
- [ ] Week 1: 1.0 position size
- [ ] Week 2: 1.5 position size (if profitable)
- [ ] Week 3: 2.0 position size (if profitable)
- [ ] Stop scaling if losses exceed limits

---

## STEP 11: Set Up Monitoring (recommended)

### 11.1 Create Monitoring Script
```bash
#!/bin/bash
# monitor.sh
while true; do
    echo "=== Trading Bot Status ==="
    tail -5 logs/trading_bot.log
    echo ""
    echo "Last update: $(date)"
    sleep 60
done
```

- [ ] Monitoring script created
- [ ] Can run in separate terminal

### 11.2 Set Up Alerts
- [ ] Email notification on errors
- [ ] Telegram bot notifications (optional)
- [ ] Daily P&L report (optional)

---

## TROUBLESHOOTING CHECKLIST

If something goes wrong, check:

### Connection Issues
- [ ] Is MetaTrader5 desktop app running?
- [ ] Are you logged into FXpro?
- [ ] Is account number correct?
- [ ] Is network connection active?

### Symbol Issues
- [ ] Does symbol exist for your account?
- [ ] Is symbol name spelled correctly?
- [ ] Is symbol available 24/5 or limited hours?
- [ ] Try major pair (EURUSD) first

### Data Issues
- [ ] Are market hours active?
- [ ] Is there enough data (100+ candles)?
- [ ] Is timeframe correct?
- [ ] Check `logs/trading_bot.log` for errors

### Trading Issues
- [ ] Is account balance sufficient?
- [ ] Is margin available?
- [ ] Are position limits set correctly?
- [ ] Is signal strength above 50%?

### Documentation
- [ ] Read `FXPRO_SETUP_STEPS.md` → Troubleshooting
- [ ] Read `FXPRO_QUICK_REFERENCE.md` → Commands
- [ ] Check `logs/trading_bot.log` → Errors

---

## Next Steps After This Checklist

- [ ] Optimize ichimoku periods (if desired)
- [ ] Add additional trading pairs
- [ ] Implement alert system
- [ ] Set up monitoring dashboard
- [ ] Add more features from roadmap

---

## Documentation Reference

| Document | Purpose | Read When |
|----------|---------|-----------|
| `FXPRO_INTEGRATION_COMPLETE.md` | Overview | Getting started |
| `FXPRO_SETUP_STEPS.md` | Detailed setup | During setup |
| `FXPRO_QUICK_REFERENCE.md` | Quick commands | During coding |
| `FXPRO_DOCUMENTATION_INDEX.md` | Navigation | Looking for info |
| `IMPLEMENTATION_SUMMARY.md` | Technical details | Need details |
| `MT5_CONNECTOR_GUIDE.md` | Implementation | For developers |

---

## Support Resources

```
FXpro Support:        https://www.fxpro.com/support
MetaTrader5 Help:     https://www.metatrader5.com/en/help
Python MT5 Docs:      https://www.mql5.com/en/docs/integration/python_metatrader5
```

---

## Success Metrics

You're successful when:

- [x] MetaTrader5 installed
- [x] Code reviewed and understood
- [ ] All tests passed
- [ ] First trading cycle completed
- [ ] Paper trading running 24+ hours
- [ ] Signals generating correctly
- [ ] Ready for live trading

---

## Estimated Timeline

| Step | Time | Total |
|------|------|-------|
| Install MT5 | 10 min | 10 min |
| FXpro Setup | 10 min | 20 min |
| Verify Code | 5 min | 25 min |
| Run Tests | 15 min | 40 min |
| Manual Test | 5 min | 45 min |
| Configure | 5 min | 50 min |
| First Cycle | 10 min | 60 min |
| Monitor (24h) | 24 hours | 1 day |
| **TOTAL** | **~2 hours + 24h monitoring** | |

---

## Final Notes

- **Keep MT5 running** in the background at all times
- **Paper trade first** before enabling live trading
- **Monitor logs** regularly for issues
- **Start small** with position sizes
- **Use stop-losses** always
- **Review signals** before trusting them
- **Backup your code** regularly

---

**You're all set! Follow this checklist step by step and you'll have FXpro trading running smoothly.**

Good luck with your trading!

---

**Status:** Ready to implement
**Complexity:** Beginner to Intermediate
**Time Commitment:** 1-2 hours setup + ongoing monitoring
**Risk Level:** Configurable (paper → live)

