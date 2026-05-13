# 📊 Ichimoku Trading Bot - Dashboard Guide

## Overview

The Trading Bot Dashboard is a comprehensive web interface for real-time monitoring, visualization, and control of your Ichimoku trading bot. It provides live charts, trade analytics, and bot status monitoring.

## Features

### 1. **Real-Time Price Charts**
- Candlestick chart showing OHLC (Open, High, Low, Close) prices
- Ichimoku Cloud components overlay:
  - **Tenkan-sen** (9-period line) - Red
  - **Kijun-sen** (26-period line) - Teal
  - **Senkou Span A & B** - Shaded cloud area
  - **Chikou Span** - Lagging span
- Volume indicator below price chart
- Auto-scaling and zoom controls
- Updates every 10 seconds

### 2. **Live Trading Signals**
- Current signal status (STRONG_BUY, BUY, NEUTRAL, SELL, STRONG_SELL)
- Signal confidence percentage
- Signal reasoning (why the bot thinks this is a good/bad trade)
- Color-coded signal boxes for quick visual reference
  - 🟢 **Green** = BUY signals
  - 🟡 **Orange** = NEUTRAL signal
  - 🔴 **Red** = SELL signals

### 3. **Price Levels**
- **Support Level** - Where the price typically bounces up
- **Resistance Level** - Where the price typically faces selling pressure
- Automatically calculated from Ichimoku data
- Helpful for placing stop losses and take profits

### 4. **Sentiment Analysis**
- Overall sentiment score (-1.0 to +1.0)
- Sentiment strength percentage
- Market recommendation based on sentiment
- Components analyzed:
  - Price momentum
  - Volume analysis
  - Social sentiment keywords
  - News sentiment (when available)

### 5. **Trade Statistics**
- Total trades executed
- Winning vs losing trades
- Win rate percentage
- Total profit/loss (P&L)
- Real-time updates as trades are executed

### 6. **Trade History**
- Recent trades table showing:
  - Trade timestamp
  - Trade type (BUY/SELL)
  - Trading pair
  - Entry price
  - Trade amount
  - Signal that triggered the trade
  - Current trade status
- Sortable and filterable
- Shows up to 10 most recent trades

### 7. **Bot Status**
- Current exchange and trading pair
- Current price display
- Trading mode (Paper or Live)
- Bot uptime counter
- Running/stopped status indicator

### 8. **Controls**
- **Start Button** - Begin bot analysis and trading
- **Stop Button** - Pause bot operations
- Safe controls with confirmation prompts

---

## How to Launch

### Method 1: Using Launch Script (Recommended)
```powershell
python launch_dashboard.py
```
- Automatically starts the dashboard
- Opens browser to http://localhost:5000
- Easier for beginners

### Method 2: Direct Flask
```powershell
python dashboard.py
```
- Starts the server directly
- Navigate to http://localhost:5000 in your browser

### Method 3: Using Python Module
```powershell
python -m flask --app dashboard run --host 0.0.0.0 --port 5000
```

---

## Dashboard Views

### Main Dashboard
The default view showing all key information:
- Header with bot status and price info
- Dual-pane layout:
  - **Left**: Ichimoku chart with all indicators
  - **Right**: Trading signals, levels, sentiment

### Data Refresh
- Automatic updates every 10 seconds
- Real-time WebSocket connection (auto-reconnects)
- Manual refresh with F5 or browser refresh button

---

## Understanding the Ichimoku Components

When looking at the chart, you'll see:

1. **Tenkan-sen (Red Line)**
   - Fastest moving line
   - Represents short-term trend
   - Intersection with Kijun = entry/exit signals

2. **Kijun-sen (Teal Line)**
   - Medium-speed moving line
   - Represents medium-term trend
   - Support/resistance indicator

3. **Senkou Spans (Blue/Red Shaded Area)**
   - Leads the price by 26 periods
   - **Blue cloud** = Bull trend (price above cloud)
   - **Red cloud** = Bear trend (price below cloud)
   - Trading inside cloud = Weak signal

4. **Chikou Span (Lagging Line)**
   - Price from 26 periods ago
   - Confirmation of trend strength
   - Distance = trend momentum

---

## Reading the Signals

### STRONG_BUY (75%+ Confidence)
✓ Price above cloud  
✓ Tenkan above Kijun  
✓ Positive momentum  
✓ **Action**: Consider entering long position

### BUY (50-75% Confidence)
✓ Some bullish conditions met  
✓ Possible entry for risk-tolerant traders  
✓ **Action**: Wait for confirmation or smaller position

### NEUTRAL (30-50% Confidence)
- Mixed signals
- **Action**: Hold or wait for clarity

### SELL (Negative signals)
- Price below cloud
- Bearish crossovers
- **Action**: Exit long positions or consider shorting

### STRONG_SELL (Very bearish)
- Multiple bearish confirmations
- **Action**: Exit all positions

---

## Trade Example

Here's what you'd see when a trade is executed:

```
Timestamp: 2025-11-05 14:30:00
Type: BUY
Pair: BTC/USDT
Entry Price: $45,089.49
Amount: 0.00444 BTC
Signal: STRONG_BUY (75%)
Status: OPEN
```

In the chart, you'd see:
- 🟢 Green candlestick at entry point
- Signal box showing STRONG_BUY
- Support/resistance levels marked
- Ichimoku cloud confirming the buy

---

## Tips for Using the Dashboard

1. **Watch the Cloud**
   - Trading above cloud = Bullish
   - Trading below cloud = Bearish
   - Trading inside cloud = Caution

2. **Check Sentiment**
   - High positive sentiment + Ichimoku buy = Strong signal
   - Negative sentiment + Ichimoku buy = Weaker signal (caution)

3. **Support/Resistance**
   - Set stop losses just below support
   - Set take profits near resistance

4. **Trade Statistics**
   - Track your win rate over time
   - Adjust position size if win rate drops

5. **Paper Trading First**
   - Always test new configurations in paper mode
   - Monitor dashboard for at least 5-10 trades
   - Verify bot behavior before going live

---

## Configuration from Dashboard

While on the dashboard, you can adjust:
- Position size percentage
- Daily loss limit
- Other risk management parameters

⚠️ **Note**: Some settings like exchange and trading pair require restarting the bot.

---

## Troubleshooting

### Dashboard Not Loading
- Check if Flask is running: `http://localhost:5000`
- Verify port 5000 is not in use: `netstat -an | findstr 5000`
- Try different port: `python dashboard.py --port 8080`

### No Chart Data
- Dashboard needs at least 100 candles of data
- Wait for bot to fetch OHLCV data
- Check logs for API errors

### Trades Not Showing
- Verify `trade_history.csv` file exists
- Check bot has executed trades (watch for BUY signals)
- Paper trading mode may not persist trades

### High CPU/Memory Usage
- Reduce chart update frequency in code
- Close other browser tabs
- Check for background Python processes

---

## API Endpoints

The dashboard uses these backend APIs:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/status` | GET | Current bot status |
| `/api/analysis` | GET | Latest signal analysis |
| `/api/chart` | GET | OHLCV + Ichimoku data |
| `/api/trades` | GET | All trade history |
| `/api/trades/summary` | GET | Trade statistics |
| `/api/config` | GET | Current configuration |
| `/api/config` | POST | Update configuration |
| `/api/start` | POST | Start bot |
| `/api/stop` | POST | Stop bot |

---

## Performance Notes

- **Data Points**: Shows last 100 candles
- **Update Frequency**: 10 seconds (configurable)
- **Memory Usage**: ~50-100MB for dashboard
- **Browser Support**: Chrome, Firefox, Edge, Safari

---

## Next Steps

1. **Launch the dashboard**: `python launch_dashboard.py`
2. **Start the bot**: Click "▶ Start" button
3. **Watch for signals**: Monitor the signal box and chart
4. **Track trades**: See trades appear in history as they execute
5. **Review statistics**: Check win rate and P&L
6. **Optimize**: Adjust parameters based on dashboard insights

---

For more details, see:
- `README.md` - Main documentation
- `FINAL_STATUS.md` - Project status
- `QUICKSTART.md` - Quick reference

**Happy Trading! 📈**
