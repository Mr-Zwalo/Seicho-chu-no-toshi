# Multi-Account Bot: Quick Reference Card

---

## 🚀 Start Here (2.5 Hours)

### Step 1: FXpro Account (2 min)
```
1. Go to https://www.fxpro.com
2. Click "Open Account" → "Demo"
3. Fill form, check email
4. Login: https://my.fxpro.com
```

### Step 2: Get API Key (5 min)
```
1. Login to FXpro portal
2. Settings → API
3. Create "Ichimoku Bot" key
4. Copy API Key + Secret
5. Add to .env:
   FXPRO_API_KEY=sk_demo_...
   FXPRO_API_SECRET=sk_secret_...
```

### Step 3: Create FXproConnector (30 min)
```python
# File: src/connectors/fxpro_connector.py
# Copy code from FXPRO_INTEGRATION.md (lines 180-420)
# Paste into new file
# No modifications needed
```

### Step 4: Create AccountManager (1 hour)
```python
# File: src/accounts/account_manager.py
# Copy code from MULTI_ACCOUNT_SETUP.md (lines 850-950)
# Paste into new file
```

### Step 5: Create Multi-Account Bot (30 min)
```python
# File: multi_account_bot.py
# Copy code from FXPRO_INTEGRATION.md (lines 580-680)
# Update config file path
# Run: python multi_account_bot.py
```

---

## 📝 Configuration Files

### Create config/accounts.yaml
```yaml
accounts:
  - id: "fxpro_demo"
    broker: "fxpro"
    mode: "demo"
    api_key: "${FXPRO_API_KEY}"
    api_secret: "${FXPRO_API_SECRET}"
    symbols:
      - "EUR/USD"
      - "Gold"
      - "AAPL"

  - id: "binance_demo"
    broker: "binance"
    mode: "demo"
    api_key: "${BINANCE_API_KEY}"
    api_secret: "${BINANCE_API_SECRET}"
    symbols:
      - "BTC/USDT"
      - "ETH/USDT"

portfolio:
  max_portfolio_loss_percent: 10
  max_positions_total: 10
```

### Update .env
```bash
# FXpro
FXPRO_DEMO_API_KEY=sk_demo_YOUR_KEY
FXPRO_DEMO_API_SECRET=sk_secret_YOUR_SECRET

# Portfolio
MAX_PORTFOLIO_LOSS_PERCENT=10
MAX_DAILY_LOSS_PERCENT=5
```

---

## 🔌 Asset Classes Available

### FXpro - Forex (100+)
```
EUR/USD, GBP/USD, USD/JPY, USD/CHF
EUR/GBP, EUR/CHF, GBP/JPY
```

### FXpro - Stocks (500+)
```
AAPL, MSFT, TSLA, NVDA, GOOGL
JPM, WFC, GS, MS
```

### FXpro - Commodities (20+)
```
Gold, Silver, Platinum
Crude Oil, Natural Gas
Coffee, Cocoa, Wheat
```

### FXpro - Indices
```
SPX500, DAX, NIKKEI225, FTSE100
```

### Binance - Crypto (100+)
```
BTC/USDT, ETH/USDT, SOL/USDT
XRP/USDT, ADA/USDT
```

---

## 💡 Architecture Overview

### Current (Single Account)
```
.env
  ↓
Settings → ExchangeConnector → TradingBot
```

### New (Multi-Account)
```
.env + config/accounts.yaml
  ↓
AccountManager (manages multiple connectors)
  ├── FXproConnector (EUR/USD, stocks, commodities)
  └── CCXTConnector (BTC/USDT, crypto)
  ↓
PortfolioManager (aggregates stats)
  ↓
MultiAccountBot (runs trading logic)
```

---

## 🎯 Key Code Patterns

### Pattern 1: Create Connector
```python
from src.connectors.fxpro_connector import FXproConnector

connector = FXproConnector(
    account_id="fxpro_demo",
    api_key="sk_demo_...",
    api_secret="sk_secret_...",
    sandbox=True
)
await connector.connect()
```

### Pattern 2: Get Quote
```python
quote = await connector.get_quote("EUR/USD")
print(f"EUR/USD: {quote['last']}")
```

### Pattern 3: Get OHLCV
```python
ohlcv = await connector.get_ohlcv(
    symbol="EUR/USD",
    timeframe="15m",
    limit=100
)
# Returns: [[timestamp, open, high, low, close, volume], ...]
```

### Pattern 4: Place Order
```python
order = await connector.place_order(
    symbol="EUR/USD",
    side="buy",
    order_type="market",
    amount=1.0  # 1 lot
)
```

### Pattern 5: Get Portfolio Stats
```python
stats = await portfolio_manager.get_portfolio_stats()
print(f"Total: ${stats['total_balance']}")
print(f"Accounts: {stats['accounts_active']}")
print(f"Positions: {stats['total_positions']}")
```

---

## 📊 Available Symbols

### Popular FXpro Symbols

**Best for Ichimoku (Forex)**
| Symbol | Hours | Spread | Volatility |
|--------|-------|--------|-----------|
| EUR/USD | 24/5 | 0.8 pips | High |
| GBP/USD | 24/5 | 1.5 pips | High |
| USD/JPY | 24/5 | 2.0 pips | Medium |

**Trending (Commodities)**
| Symbol | Hours | Spread | Volatility |
|--------|-------|--------|-----------|
| Gold | 24/5 | 0.3 pips | Medium |
| Silver | 24/5 | 3 pips | High |
| Crude Oil | 24/5 | 4 pips | Very High |

**Liquid (Stocks)**
| Symbol | Hours | Spread | Volume |
|--------|-------|--------|--------|
| AAPL | 9:30-16:00 EST | 0.01 | Very High |
| MSFT | 9:30-16:00 EST | 0.01 | Very High |
| TSLA | 9:30-16:00 EST | 0.02 | Very High |

**Index (Easy)**
| Symbol | Hours | Spread |
|--------|-------|--------|
| SPX500 | 9:30-16:00 EST | 1 point |
| DAX | 8:00-22:00 CET | 1 point |
| NIKKEI225 | 9:00-15:00 JST | 5 points |

---

## ⚙️ Risk Settings

### Conservative (Recommended)
```yaml
portfolio:
  max_portfolio_loss_percent: 10
  max_daily_loss_percent: 5
  max_consecutive_losses: 3
  max_leverage: 1.0
  min_signal_strength: 70  # Only trade STRONG_BUY/STRONG_SELL
```

### Moderate (Balanced)
```yaml
portfolio:
  max_portfolio_loss_percent: 15
  max_daily_loss_percent: 7
  max_consecutive_losses: 5
  max_leverage: 1.5
  min_signal_strength: 60  # Trade BUY signals
```

### Aggressive (High Risk)
```yaml
portfolio:
  max_portfolio_loss_percent: 20
  max_daily_loss_percent: 10
  max_consecutive_losses: 7
  max_leverage: 2.0
  min_signal_strength: 50  # Trade all signals
```

---

## 🧪 Testing Checklist

### Connection Testing
- [ ] FXpro API key valid
- [ ] FXpro connector connects
- [ ] Can fetch EUR/USD quote
- [ ] Can fetch OHLCV data
- [ ] Binance connector still works
- [ ] Both accounts connect simultaneously

### Data Testing
- [ ] EUR/USD OHLCV has 100 candles
- [ ] AAPL OHLCV has 100 candles
- [ ] Gold OHLCV has 100 candles
- [ ] All symbols return valid prices
- [ ] Timestamps are correct

### Trading Testing
- [ ] Paper order executes on EUR/USD
- [ ] Paper order executes on AAPL
- [ ] Paper order executes on BTC/USDT
- [ ] Portfolio balance updates
- [ ] Position tracking works
- [ ] Risk limits enforced

### Strategy Testing
- [ ] Ichimoku generates signals
- [ ] EUR/USD trades execute
- [ ] AAPL trades execute
- [ ] BTC/USDT trades execute
- [ ] Multiple trades in one cycle
- [ ] 50+ trades without errors

---

## 🚨 Common Errors & Fixes

### Error: "FXpro connection failed"
```
Fix: Check API key and secret in .env
Verify: https://my.fxpro.com/settings/api
```

### Error: "No OHLCV data"
```
Fix: Market hours? Stocks only trade 9:30-16:00 EST
Try: Use forex (EUR/USD) which trades 24/5
```

### Error: "Insufficient balance"
```
Fix: Demo account balance too low
Solution: Create new demo account (automatic $100k)
```

### Error: "Rate limit exceeded"
```
Fix: Too many API calls
Solution: Reduce symbol count or increase interval
```

### Error: "Module not found"
```
Fix: Dependencies not installed
Solution: pip install -r requirements.txt
```

---

## 📈 Performance Targets

### Day 1-7 (Learning Phase)
```
Goal: 50+ trades, 50%+ win rate
Expected P&L: $0-500
Focus: Understand signals
```

### Week 2-4 (Optimization Phase)
```
Goal: 100+ trades, 55%+ win rate
Expected P&L: $500-2000
Focus: Refine strategy
```

### Month 2+ (Scale Phase)
```
Goal: 200+ trades, 60%+ win rate
Expected P&L: $2000+
Focus: Add real money (optional)
```

---

## 🎓 Learning Resources

### Files to Read (in order)
1. **MULTI_ACCOUNT_SUMMARY.md** (this file) - Quick overview
2. **FXPRO_INTEGRATION.md** - Implementation guide
3. **MULTI_ACCOUNT_SETUP.md** - Full architecture
4. **REFACTORING_GUIDE.md** - Technical details

### Code to Study
```
FXproConnector class (src/connectors/fxpro_connector.py)
  → Understand how to interact with broker APIs

AccountManager class (src/accounts/account_manager.py)
  → Understand multi-account management

PortfolioManager class (src/portfolio/portfolio_manager.py)
  → Understand portfolio-level risk

multi_account_bot.py
  → Main trading loop orchestration
```

### Practice Exercises
1. Trade EUR/USD only for 1 week
2. Add Gold, test 2 symbols
3. Add AAPL, test 3 symbols
4. Add BTC/USDT, test 4 symbols + 2 accounts
5. Run with all accounts 24/7

---

## 📞 Support

### Before Opening Live Account
- [ ] 50+ paper trades completed
- [ ] 60%+ win rate achieved
- [ ] Daily routines established
- [ ] Risk management tested

### Starting Real Money (Optional)
```
Step 1: Open FXpro live account ($100 min)
Step 2: Change config: mode: "live"
Step 3: Use same code, different account
Step 4: Start with 0.01 lot size (10x smaller than demo)
Step 5: Monitor daily
Step 6: Scale if profitable
```

---

## ✅ Success Metrics

### Technical Success
✅ All 4 connectors working (FXpro, Binance, etc.)  
✅ Portfolio manager aggregating stats  
✅ Multi-account bot running 24/7  
✅ 0 connection errors in 7 days  

### Trading Success
✅ 50+ paper trades executed  
✅ 60%+ win rate achieved  
✅ $500+ profit on $10k account  
✅ No daily limit breaches  

### Operational Success
✅ Dashboard shows all accounts  
✅ Email alerts working  
✅ Trade logs tracked  
✅ Risk limits enforced  

---

## 🎯 Next Action

**Pick one:**

**Option 1: Deep Dive (Read First)**
- Read: MULTI_ACCOUNT_SETUP.md (40 min)
- Read: FXPRO_INTEGRATION.md (30 min)
- Then: Start implementation

**Option 2: Hands-On (Code First)**
- Create FXpro account (2 min)
- Copy FXproConnector code (30 min)
- Test EUR/USD (30 min)
- Then: Read docs while it runs

**Option 3: Full Plan (Everything)**
- Read: All 4 guides (2 hours)
- Implement: All code (8 hours)
- Test: All scenarios (4 hours)
- Deploy: Multi-account bot (1 hour)

---

## 📊 File Sizes & Times

| File | Size | Read Time | Implement Time |
|------|------|-----------|----------------|
| MULTI_ACCOUNT_SUMMARY.md | 5 KB | 5 min | N/A |
| FXPRO_INTEGRATION.md | 120 KB | 30 min | 2.5 hours |
| MULTI_ACCOUNT_SETUP.md | 180 KB | 45 min | 8 hours |
| REFACTORING_GUIDE.md | 90 KB | 30 min | 3 hours |

**Total: 2 hours reading, 12-15 hours implementation**

---

## 🚀 Ready?

**Let's go!**

1. Create FXpro account (2 min): https://www.fxpro.com
2. Get API key (5 min)
3. Read FXPRO_INTEGRATION.md (30 min)
4. Implement FXproConnector (30 min)
5. Test connection (15 min)
6. Done! 🎉

Then gradually add:
- More symbols (gold, stocks)
- More accounts (binance)
- Multi-account bot
- Real trading (optional)

---

## 💬 Questions?

**Which guide?**
- Quick start → FXPRO_INTEGRATION.md
- Full architecture → MULTI_ACCOUNT_SETUP.md
- Code changes → REFACTORING_GUIDE.md
- Overview → This file

**Next step?** Start with FXpro account creation. It's instant and free!

