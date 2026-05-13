# 🚀 Quick Start - Dashboard & Live Trading

## Start the Dashboard

### Option 1: Automated Launch (Recommended)
```powershell
python launch_dashboard.py
```
✓ Automatically opens browser  
✓ Starts the web server  
✓ Shows helpful messages  

### Option 2: Direct Dashboard Start
```powershell
python dashboard.py
```
Then open: http://localhost:5000 in your browser

---

## Dashboard URL

```
http://localhost:5000
```

### If running on different machine:
```
http://<your-ip>:5000
```

---

## What You'll See

### 📊 Main Dashboard with 3 Sections:

#### 1. **Header** (Top Bar)
- Bot status indicator (green = running)
- Current price
- Exchange & pair info
- Trading mode (Paper/Live)
- Start/Stop buttons

#### 2. **Charts Section**
- Real-time candlestick chart
- Ichimoku Cloud overlay:
  - Tenkan-sen (red line)
  - Kijun-sen (teal line)
  - Cloud bands (blue/red)
- Volume bars at bottom
- Updates every 10 seconds

#### 3. **Analytics Panels** (Right side)
- **Current Signal Box**: Shows BUY/SELL/NEUTRAL with confidence %
- **Price Levels**: Support & Resistance
- **Sentiment Analysis**: Overall score, strength, recommendation
- **Trade Statistics**: Wins/Losses/Win Rate/Total P&L
- **Recent Trades Table**: All executed trades

---

## Dashboard Features

| Feature | Purpose | Details |
|---------|---------|---------|
| 🟢 Start | Begin trading/analysis | Click to start bot |
| ⏹ Stop | Pause bot | Click to stop |
| 📈 Chart | View price & indicators | Auto-updating |
| 📊 Signals | See buy/sell signals | Color-coded boxes |
| 💰 Stats | Track performance | Win rate, P&L |
| 📝 Trades | Trade history | Last 10 trades |

---

## Step-by-Step Usage

### Step 1: Launch Dashboard
```powershell
python launch_dashboard.py
```

### Step 2: Wait for Data Loading
Browser opens → Dashboard loads → Initial data fetching

### Step 3: Review Configuration
Check header for:
- ✓ Exchange: binance
- ✓ Pair: BTC/USDT
- ✓ Mode: Paper
- ✓ Price: Shows current BTC price

### Step 4: Start the Bot
Click **"▶ Start"** button in top-right

### Step 5: Watch for Signals
- Monitor the "Current Signal" box
- Watch chart for Ichimoku indicators
- See trades in "Recent Trades" table

### Step 6: Monitor Performance
- Watch "Trade Statistics" for:
  - Total trades executed
  - Win rate percentage
  - Profit/Loss (P&L)

---

## Reading the Chart

### Ichimoku Indicators on Chart:

```
OHLC Candlesticks (Main Price)
├── Tenkan-sen (Red) - 9-period high/low
├── Kijun-sen (Teal) - 26-period high/low
├── Senkou Span A & B (Cloud) - Future support/resistance
└── Volume (Bottom) - Trading volume

When Price > Cloud = BULLISH ✓ (BUY signals stronger)
When Price < Cloud = BEARISH ✗ (SELL signals stronger)
When Price IN Cloud = UNCERTAIN ⚠️ (Weak signals)
```

---

## Understanding Signals

### 🟢 STRONG_BUY (Green) - 75%+ Confidence
- Price above cloud
- Tenkan > Kijun
- Strong momentum
- **Action**: Best entry opportunity

### 🟢 BUY (Light Green) - 50-75%
- Some bullish indicators
- Mixed signals
- **Action**: Valid entry for risky traders

### 🟡 NEUTRAL (Orange) - 30-50%
- Conflicting signals
- **Action**: HOLD, wait for clarity

### 🔴 SELL (Pink) - Negative
- Price below cloud
- Bearish crossover
- **Action**: Consider exiting

### 🔴 STRONG_SELL (Red) - Highly negative
- Multiple bearish confirms
- Strong downtrend
- **Action**: Exit all positions

---

## Trade Example

When a trade happens, you'll see:

### In the Chart:
- 🟢 Green candle at entry point (BUY)
- 🔴 Red candle at entry point (SELL)
- Signal strength indicator

### In Recent Trades Table:
```
Time               Type   Pair      Entry Price  Amount      Signal        Status
2025-11-05 14:30   BUY    BTC/USDT  $45,089.49   0.00444 BTC STRONG_BUY    OPEN
```

### In Statistics:
- Total Trades: +1
- Winning Trades: 1
- Win Rate: 100%

---

## Key Tips

1. **Paper Mode First**
   - Always test in paper mode first
   - Watch 5-10 trades before going live
   - Verify bot behavior

2. **Watch the Cloud**
   - Price above = Bullish zone
   - Price below = Bearish zone
   - Price in cloud = No clear trend

3. **Check Sentiment**
   - Positive sentiment + BUY signal = Strong
   - Negative sentiment + BUY signal = Weak

4. **Use Support/Resistance**
   - Put stop-loss just below support
   - Put take-profit near resistance

5. **Monitor Win Rate**
   - 50%+ is breakeven
   - 55%+ is profitable
   - 60%+ is very good

---

## Troubleshooting

### Dashboard Won't Load
```powershell
# Check if port 5000 is in use
netstat -an | findstr 5000

# Try different port
python dashboard.py --port 8080
```

### No Chart Data
- Wait 30 seconds for initial data
- Check bot is running (green indicator)
- Verify internet connection

### Can't See Trades
- Bot needs to execute trades first
- May be waiting for good signal
- Check signal confidence > 60%

### High CPU Usage
- Dashboard auto-updates every 10s
- Close unused browser tabs
- Check for background processes

---

## Dashboard URLs by Machine

### Local Machine
```
http://localhost:5000
or
http://127.0.0.1:5000
```

### From Another Computer (Same Network)
```
http://<YOUR-IP>:5000
```
Find your IP:
```powershell
ipconfig | findstr IPv4
```

### From Outside (Port Forwarding Needed)
```
http://<YOUR-PUBLIC-IP>:5000
```
⚠️ Only do this if you have proper security!

---

## Common Workflows

### Testing New Strategy
1. Launch dashboard
2. Click **Start**
3. Monitor for 10+ trades
4. Check win rate
5. If < 50%, adjust parameters
6. Repeat until profitable

### Going Live
1. Test in paper mode first
2. Achieve 60%+ win rate
3. Update .env with PAPER_TRADING=false
4. Restart bot
5. Deploy!

### Monitoring Live Trading
1. Keep dashboard open
2. Watch for anomalies
3. Ready to hit **Stop** if needed
4. Review trades daily

---

## Performance Expectations

| Component | Performance |
|-----------|-------------|
| Page Load | < 2 seconds |
| Chart Update | Every 10 seconds |
| API Response | < 500ms |
| Memory Usage | ~100MB |
| CPU Usage | Low (< 5%) |

---

## Next Steps

1. **Launch Dashboard**: `python launch_dashboard.py`
2. **Start Bot**: Click green "Start" button
3. **Watch Signals**: Monitor for BUY/SELL signals
4. **Track Trades**: See trades in history table
5. **Review Stats**: Check win rate and P&L
6. **Go Live**: When confident, switch to live mode

---

**Happy Trading! 📈**

Questions? See `DASHBOARD_GUIDE.md` for detailed documentation.
