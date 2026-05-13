# Quick Start Guide

## 1. Initial Setup (Windows PowerShell)

```powershell
# Run setup script
.\setup.ps1

# Or manually:
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

## 2. Configure Your Exchange

Edit `.env` file:

```env
EXCHANGE_NAME=binance
EXCHANGE_API_KEY=your_api_key_here
EXCHANGE_API_SECRET=your_api_secret_here
EXCHANGE_SANDBOX=true
PAPER_TRADING=true
```

### Available Exchanges (South Africa)

| Exchange | Status | Notes |
|----------|--------|-------|
| **Binance** | ✅ | Largest, most liquidity |
| **Kraken** | ✅ | Very reliable |
| **Bybit** | ✅ | Good for derivatives |
| **Luno** | ✅ | Local SA support |
| **Valr** | ✅ | Crypto-native local |

## 3. Test Paper Trading

```powershell
# Run 5 analysis cycles (paper mode, no risk)
python main.py --paper

# Run 10 cycles
python main.py --paper --cycles 10
```

### Expected Output

```
🚀 [2024-11-04 10:30:15] Bot initialized: binance | Paper: True
📄 [2024-11-04 10:30:15] PAPER TRADING MODE - No real funds at risk
--- Cycle 1/5 ---
[2024-11-04 10:30:17] INFO: Analyzing BTC/USDT on 15m...
[2024-11-04 10:30:18] INFO: Signal: BUY (Strength: 65%)
[2024-11-04 10:30:18] INFO: Price: 45234.50 | Support: 44100.25 | Resistance: 46500.75
[2024-11-04 10:30:18] INFO: Reasons: Price above cloud (bullish), Tenkan above Kijun (bullish)
[2024-11-04 10:30:18] INFO: Portfolio - Balance: $10000.00 | Open Positions: 0 | Daily Trades: 0
```

## 4. Understanding Signals

### STRONG_BUY (≥75% strength)
- ✅ Price above cloud
- ✅ Tenkan-sen > Kijun-sen
- ✅ Chikou Span bullish
- **Action**: Enter long position

### BUY (50-75% strength)
- ✅ 1-2 bullish conditions met
- **Action**: Conservative entry or scale in

### NEUTRAL (40-60% strength)
- ⚠️ Mixed signals or price in cloud
- **Action**: Wait for confirmation

### SELL (25-50% strength)
- ❌ 1-2 bearish conditions met
- **Action**: Close longs or prepare shorts

### STRONG_SELL (≤25% strength)
- ❌ Price below cloud
- ❌ Tenkan-sen < Kijun-sen
- ❌ Chikou Span bearish
- **Action**: Exit positions, avoid longs

## 5. Monitor Logs

```powershell
# Watch in real-time
Get-Content logs/trading_bot.log -Wait

# View last 20 lines
Get-Content logs/trading_bot.log -Tail 20

# Search for trades
Select-String "Position" logs/trading_bot.log
```

## 6. Security Checklist Before Going Live

- [ ] Never commit `.env` file
- [ ] Test paper trading for 2+ weeks
- [ ] Verify all 4 Ichimoku components calculate correctly
- [ ] Set conservative position sizing (1-2%)
- [ ] Enable API key rotation
- [ ] Use IP whitelisting on exchange
- [ ] Test emergency stop procedures
- [ ] Verify stop-loss logic works correctly
- [ ] Review all logs for sensitive data

## 7. Running Tests

```powershell
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test
pytest tests/test_ichimoku.py -v
```

## 8. Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'ccxt'"

```powershell
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: ".env not found"

```powershell
# Create from template
copy .env.example .env
# Then edit .env with your credentials
```

### Issue: "Authentication Error"

```powershell
# Check:
# 1. API key is correct
# 2. API secret is correct
# 3. Exchange account has API enabled
# 4. SANDBOX mode is on if using testnet
```

### Issue: "Rate limit exceeded"

The bot automatically handles rate limiting. If you see this:
- Bot waits automatically
- Check CCXT logs
- Reduce request frequency

### Issue: No signals generated

```powershell
# Check:
# 1. Market has enough history (100+ candles)
# 2. Timeframe is set correctly (15m, 1h, 4h, 1d)
# 3. Trading pair exists on exchange
```

## 9. Next Steps

1. ✅ **Now**: Test paper trading for 1-2 weeks
2. **Later**: Gradually transition to live trading
3. **Future**: Add advanced strategies and risk management

## 📚 Resources

- [Ichimoku Strategy Guide](https://en.wikipedia.org/wiki/Ichimoku_Kinky_Hyo)
- [CCXT Documentation](https://github.com/ccxt/ccxt)
- [Crypto Trading Tips](https://www.investopedia.com/)
- [Risk Management](https://www.investopedia.com/terms/r/riskmanagement.asp)

---

**Remember**: Start small, test thoroughly, and never risk more than you can afford to lose! 🎯
