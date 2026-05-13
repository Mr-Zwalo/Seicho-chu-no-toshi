# MetaTrader5 Connector Implementation Guide

**Goal**: Connect your bot to FXpro via MetaTrader5  
**Time**: 2 hours setup + 1 hour integration  
**Result**: Full FXpro automation alongside Binance

---

## Quick Setup Checklist

- [ ] Download MetaTrader5 (15 min)
- [ ] Login to FXpro in MT5 (5 min)
- [ ] Install Python package (2 min)
- [ ] Create MT5 connector class (30 min)
- [ ] Integrate with TradingBot (30 min)
- [ ] Test paper trading (30 min)

---

## Step 1: Download & Setup MetaTrader5

### Windows
```powershell
# 1. Download
Invoke-WebRequest -Uri "https://download.mql5.com/mt5/mt5setup.exe" -OutFile "mt5setup.exe"

# 2. Install (or double-click the file)
Start-Process .\mt5setup.exe

# 3. Complete installation wizard
# Choose installation directory
# Accept terms
```

### Mac
```bash
# Available on App Store
# Search "MetaTrader 5"
# Install from official MQL5 account
```

### Linux
```bash
# Install via Wine or use cloud version
# Or use cTrader as alternative (if available)
```

---

## Step 2: Login to FXpro in MT5

1. **Open MetaTrader5**
2. **File** → **Login**
3. **Select Broker**:
   - Search: "FXpro"
   - Choose: "FXpro-Demo" (or "FXpro-Live")
4. **Enter Credentials**:
   - Login: Your FXpro account number
   - Password: Your MT5 password (not FXpro password!)
   - Server: FXpro-Demo or FXpro-Live
5. **Click Login**

### What You Should See
```
FXpro Account Successfully Connected
Account: 1234567
Balance: $100,000 (for demo)
Equity: $100,000
```

### Keep MT5 Running
- Leave MT5 open 24/7 (minimize is fine)
- Your bot will communicate with MT5 automatically
- When bot closes, account is disconnected

---

## Step 3: Install Python Package

```bash
# In your trading-bot folder
pip install MetaTrader5

# Verify installation
python -c "import MetaTrader5; print('✅ MetaTrader5 installed')"
```

---

## Step 4: Create MT5 Connector Class

Create: `src/exchange/mt5_connector.py`

```python
"""
MetaTrader5 Connector for FXpro
Handles all trading operations via MT5 terminal
"""

import MetaTrader5 as mt5
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import pandas as pd
import asyncio
from src.utils.logger import setup_logger

logger = setup_logger("mt5_connector")


class MetaTrader5Connector:
    """
    Connector for FXpro via MetaTrader5 terminal.
    
    Requirements:
    - MetaTrader5 must be running with FXpro account logged in
    - Python MT5 package installed: pip install MetaTrader5
    """

    def __init__(self, account_number: str = None):
        """
        Initialize MT5 connection.
        
        Args:
            account_number: Optional, for info logging
        """
        self.account_number = account_number or "unknown"
        self.connection_active = False
        self._connect()

    def _connect(self) -> bool:
        """Establish connection to MT5 terminal."""
        try:
            # Initialize MT5 connection
            if not mt5.initialize():
                logger.error("Failed to initialize MT5 connection")
                logger.error(f"Error: {mt5.last_error()}")
                return False

            # Verify connection
            account_info = mt5.account_info()
            if account_info is None:
                logger.error("No account connected to MT5")
                return False

            self.connection_active = True
            logger.info(f"✅ Connected to MT5 - Account: {account_info.name}")
            logger.info(f"   Balance: {account_info.balance} {account_info.currency}")
            logger.info(f"   Server: {account_info.server}")

            return True

        except Exception as e:
            logger.error(f"MT5 Connection Error: {str(e)}")
            return False

    def disconnect(self):
        """Disconnect from MT5."""
        try:
            mt5.shutdown()
            self.connection_active = False
            logger.info("Disconnected from MT5")
        except Exception as e:
            logger.error(f"Error disconnecting: {str(e)}")

    async def get_account_info(self) -> Dict[str, Any]:
        """Get current account information."""
        try:
            if not self.connection_active:
                return {}

            acc = mt5.account_info()
            if acc is None:
                return {}

            return {
                "balance": acc.balance,
                "equity": acc.equity,
                "margin": acc.margin,
                "margin_free": acc.margin_free,
                "margin_level": acc.margin_level,
                "currency": acc.currency,
                "server": acc.server,
                "profit": acc.profit,
                "leverage": acc.leverage,
            }
        except Exception as e:
            logger.error(f"Error getting account info: {str(e)}")
            return {}

    async def get_ohlcv(
        self,
        symbol: str,
        timeframe: str = "H1",
        limit: int = 100,
    ) -> List[List[float]]:
        """
        Get historical OHLCV data.
        
        Args:
            symbol: Symbol name (e.g., "EURUSD", "GOLD", "AAPL")
            timeframe: Timeframe (e.g., "M15", "H1", "D1")
            limit: Number of candles to fetch
        
        Returns:
            List of [timestamp, open, high, low, close, volume]
        """
        try:
            if not self.connection_active:
                logger.error("MT5 not connected")
                return []

            # Convert timeframe to MT5 format
            mt5_timeframe = self._convert_timeframe(timeframe)

            # Fetch rates
            rates = mt5.copy_rates_from_pos(symbol, mt5_timeframe, 0, limit)

            if rates is None:
                logger.warning(f"No data for {symbol}")
                return []

            # Convert to OHLCV format
            ohlcv = []
            for rate in rates:
                ohlcv.append([
                    int(rate['time'] * 1000),  # timestamp in ms
                    rate['open'],
                    rate['high'],
                    rate['low'],
                    rate['close'],
                    rate['tick_volume'],  # volume
                ])

            logger.debug(f"Fetched {len(ohlcv)} candles for {symbol}")
            return ohlcv

        except Exception as e:
            logger.error(f"Error fetching OHLCV for {symbol}: {str(e)}")
            return []

    async def get_current_price(self, symbol: str) -> Dict[str, float]:
        """
        Get current bid/ask prices.
        
        Args:
            symbol: Symbol name (e.g., "EURUSD")
        
        Returns:
            {"bid": 1.0850, "ask": 1.0851}
        """
        try:
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                logger.warning(f"No tick data for {symbol}")
                return {}

            return {
                "bid": tick.bid,
                "ask": tick.ask,
                "timestamp": tick.time,
            }
        except Exception as e:
            logger.error(f"Error getting price for {symbol}: {str(e)}")
            return {}

    async def place_order(
        self,
        symbol: str,
        side: str,
        amount: float,
        order_type: str = "market",
        price: Optional[float] = None,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Place a new order.
        
        Args:
            symbol: Symbol (e.g., "EURUSD")
            side: "BUY" or "SELL"
            amount: Order size (e.g., 0.1 lots)
            order_type: "market" or "limit"
            price: Price for limit orders
            stop_loss: Stop loss price
            take_profit: Take profit price
        
        Returns:
            {"order_id": 123456, "status": "success", ...}
        """
        try:
            if not self.connection_active:
                return {"status": "error", "message": "MT5 not connected"}

            # Determine order type
            if order_type.lower() == "market":
                mt5_type = mt5.ORDER_TYPE_BUY if side.upper() == "BUY" else mt5.ORDER_TYPE_SELL
            else:
                mt5_type = mt5.ORDER_TYPE_BUY_LIMIT if side.upper() == "BUY" else mt5.ORDER_TYPE_SELL_LIMIT

            # Get current price for market orders
            if order_type.lower() == "market":
                tick = mt5.symbol_info_tick(symbol)
                price = tick.ask if side.upper() == "BUY" else tick.bid

            # Build order request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": amount,
                "type": mt5_type,
                "price": price,
                "sl": stop_loss or 0,
                "tp": take_profit or 0,
                "comment": "Ichimoku Bot Order",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_FOK,
            }

            # Send order
            result = mt5.order_send(request)

            if result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"Order failed: {result.comment}")
                return {
                    "status": "error",
                    "message": result.comment,
                    "retcode": result.retcode,
                }

            logger.info(f"✅ Order placed: {side} {amount} {symbol} @ {price}")
            return {
                "status": "success",
                "order_id": result.order,
                "deal": result.deal,
                "price": price,
            }

        except Exception as e:
            logger.error(f"Error placing order: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def get_positions(self) -> List[Dict[str, Any]]:
        """Get all open positions."""
        try:
            if not self.connection_active:
                return []

            positions = mt5.positions_get()
            if positions is None:
                return []

            result = []
            for pos in positions:
                result.append({
                    "ticket": pos.ticket,
                    "symbol": pos.symbol,
                    "side": "BUY" if pos.type == mt5.ORDER_TYPE_BUY else "SELL",
                    "volume": pos.volume,
                    "open_price": pos.price_open,
                    "current_price": pos.price_current,
                    "profit": pos.profit,
                    "commission": pos.commission,
                    "open_time": pos.time,
                })

            return result

        except Exception as e:
            logger.error(f"Error fetching positions: {str(e)}")
            return []

    async def close_position(
        self,
        ticket: int,
        symbol: str,
        volume: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Close a position.
        
        Args:
            ticket: Position ticket number
            symbol: Symbol
            volume: Optional partial close volume
        
        Returns:
            Success/failure status
        """
        try:
            if not self.connection_active:
                return {"status": "error", "message": "MT5 not connected"}

            # Get position info
            positions = mt5.positions_get(ticket=ticket)
            if not positions:
                return {"status": "error", "message": f"Position {ticket} not found"}

            pos = positions[0]
            close_volume = volume or pos.volume
            close_side = "SELL" if pos.type == mt5.ORDER_TYPE_BUY else "BUY"

            # Place closing order
            tick = mt5.symbol_info_tick(symbol)
            close_price = tick.bid if close_side == "SELL" else tick.ask

            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": close_volume,
                "type": mt5.ORDER_TYPE_SELL if close_side == "SELL" else mt5.ORDER_TYPE_BUY,
                "price": close_price,
                "position": ticket,
                "comment": "Position closed by bot",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_FOK,
            }

            result = mt5.order_send(request)

            if result.retcode != mt5.TRADE_RETCODE_DONE:
                return {"status": "error", "message": result.comment}

            logger.info(f"✅ Position closed: Ticket {ticket}")
            return {"status": "success", "deal": result.deal}

        except Exception as e:
            logger.error(f"Error closing position: {str(e)}")
            return {"status": "error", "message": str(e)}

    @staticmethod
    def _convert_timeframe(timeframe_str: str) -> int:
        """Convert timeframe string to MT5 constant."""
        mapping = {
            "M1": mt5.TIMEFRAME_M1,
            "M5": mt5.TIMEFRAME_M5,
            "M15": mt5.TIMEFRAME_M15,
            "M30": mt5.TIMEFRAME_M30,
            "H1": mt5.TIMEFRAME_H1,
            "H4": mt5.TIMEFRAME_H4,
            "D1": mt5.TIMEFRAME_D1,
            "W1": mt5.TIMEFRAME_W1,
            "MN1": mt5.TIMEFRAME_MN1,
        }
        return mapping.get(timeframe_str, mt5.TIMEFRAME_H1)
```

---

## Step 5: Add to TradingBot

Update `src/strategy/bot.py`:

```python
from src.exchange.mt5_connector import MetaTrader5Connector

class TradingBot:
    def __init__(self, settings: Settings):
        # Existing code...
        self.exchange = ExchangeConnector(settings)
        
        # NEW: Add MT5/FXpro support
        self.fxpro = MetaTrader5Connector(account_number=settings.fxpro_account)
        
    async def analyze_and_trade(self, symbol: str):
        """Trade on appropriate exchange"""
        
        # FXpro symbols
        if symbol in ["EURUSD", "GOLD", "AAPL", "SPX500"]:
            ohlcv = await self.fxpro.get_ohlcv(symbol)
        else:
            # Binance symbols
            ohlcv = await self.exchange.get_ohlcv(symbol)
        
        # Rest is same for all symbols
        df = pd.DataFrame(ohlcv, columns=["timestamp", "Open", "High", "Low", "Close", "Volume"])
        signal = self.ichimoku.generate_signal(df)
        
        if signal["strength"] > 70:
            await self.execute_trade(symbol, signal)
    
    async def execute_trade(self, symbol: str, signal: Dict):
        """Execute on correct exchange"""
        
        if symbol in ["EURUSD", "GOLD", "AAPL", "SPX500"]:
            # FXpro
            result = await self.fxpro.place_order(
                symbol=symbol,
                side=signal["signal"].split("_")[0],  # BUY or SELL
                amount=0.1,  # 0.1 lots
            )
        else:
            # Binance
            result = await self.exchange.place_order(...)
        
        logger.info(f"Trade executed: {symbol} - {result}")
```

---

## Step 6: Test It

```python
# test_mt5.py
import asyncio
from src.exchange.mt5_connector import MetaTrader5Connector

async def test_mt5():
    # Initialize
    mt5 = MetaTrader5Connector()
    
    # Get account info
    acc = await mt5.get_account_info()
    print(f"Account Balance: {acc['balance']}")
    
    # Get price
    price = await mt5.get_current_price("EURUSD")
    print(f"EUR/USD: {price['bid']} / {price['ask']}")
    
    # Get OHLCV
    candles = await mt5.get_ohlcv("EURUSD", "H1", 50)
    print(f"Got {len(candles)} candles")
    
    # Get positions
    positions = await mt5.get_positions()
    print(f"Open positions: {len(positions)}")
    
    # Disconnect
    mt5.disconnect()
    print("✅ All tests passed!")

asyncio.run(test_mt5())
```

---

## Important Notes

### ⚠️ Critical Requirements
- **MT5 Must Be Running**: Keep MetaTrader5 open 24/7
- **Account Logged In**: FXpro account must be logged in
- **Python Package**: `pip install MetaTrader5`
- **No Magic**: This is a wrapper around MT5 terminal, not direct API

### 🔒 Security
- No API keys stored in code
- Connection is local (MT5 → your bot)
- All trading through your FXpro account
- Full audit trail in MT5

### ⚡ Performance
- ~200ms per request (normal for MT5)
- No rate limits (MT5 terminal handles it)
- Supports high-frequency trading

---

## Common Issues & Fixes

### "MT5 initialization failed"
**Problem**: MT5 not installed or running  
**Fix**: 
```bash
pip install MetaTrader5
# Then open MetaTrader5 and login to FXpro
```

### "No account connected to MT5"
**Problem**: No FXpro account logged in  
**Fix**:
1. Open MetaTrader5
2. File → Login
3. Select FXpro broker
4. Enter credentials

### "Symbol not found"
**Problem**: Symbol doesn't exist on FXpro  
**Fix**: Check symbol name matches FXpro (e.g., "EURUSD" not "EUR/USD")

### "Connection timeout"
**Problem**: MT5 terminal crashed/closed  
**Fix**: Restart MT5 and login again

---

## Next Steps

1. ✅ Download & install MetaTrader5
2. ✅ Login with FXpro account
3. ✅ Install Python package
4. ✅ Create MT5 connector (copy code above)
5. ✅ Add to TradingBot class
6. ✅ Test with test_mt5.py
7. ✅ Trade FXpro forex/stocks alongside Binance crypto!

**Ready to implement? Just copy the MT5 connector code and integrate it!**
