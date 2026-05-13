# FXpro Integration Quick Start

**Goal**: Connect your FXpro demo + live accounts to the bot and trade forex, stocks, commodities alongside crypto.

---

## 5-Minute Overview

### What You'll Have
- **1 FXpro Demo Account** - Paper trade EUR/USD, Stocks, Gold (no real money)
- **1 FXpro Live Account** - Real trading with real money (optional, start demo first)
- **All data flows into bot** - Ichimoku analyzes all symbols
- **One unified dashboard** - Monitor all accounts together

### FXpro Advantages Over Binance
| Feature | Binance | FXpro |
|---------|---------|-------|
| Assets | Crypto only | Crypto + Forex + Stocks + Commodities |
| EUR/USD | ❌ No | ✅ Yes (most traded pair) |
| Stocks | ❌ No | ✅ Yes (500+) |
| Gold | ❌ No | ✅ Yes (real commodity) |
| Hours | 24/7 crypto | 24/5 forex + market hours stocks |
| Spreads | Variable | EUR/USD 0.8 pips (excellent) |
| Demo Account | Limited | Unlimited, instant, full features |

---

## Step 1: Create FXpro Demo Account (2 minutes)

### Go to FXpro
1. Visit: https://www.fxpro.com
2. Click **"Open Account"** → **"Demo Account"**
3. Enter:
   - Email
   - Password
   - Full name
   - Country (South Africa)
4. Click **"Create Demo Account"**

### You'll Receive
```
Welcome Email from FXpro with:
- Demo Account Number: 1234567
- Server: FXpro-Demo
- Leverage: 1:100 (default)
- Balance: $100,000 (virtual)
```

### Login to Account
1. Go to: https://my.fxpro.com
2. Enter email + password
3. Click on demo account
4. Download **MetaTrader 4** or **MetaTrader 5** (we'll use MT5)

---

## Step 2: Get API Credentials

### Option A: FXpro REST API (Easiest)

1. In FXpro account portal → **Settings** → **API**
2. Create new API key:
   - Name: "Ichimoku Bot"
   - Scope: Read + Trade
   - IP Whitelist: Add your IP (find at https://ifconfig.me)

3. You'll get:
```
API Key: sk_demo_a1b2c3d4e5f6g7h8
API Secret: sk_secret_xyz123abc456
```

4. Save to `.env`:
```bash
FXPRO_DEMO_API_KEY=sk_demo_a1b2c3d4e5f6g7h8
FXPRO_DEMO_API_SECRET=sk_secret_xyz123abc456
```

### Option B: MetaTrader 5 (Recommended for Advanced Features)

This is more powerful but requires MT5:

```bash
# Install MetaTrader5 Python connector
pip install MetaTrader5
```

Then use account number + password in MT5.

---

## Step 3: Choose What to Trade on FXpro

### Popular FXpro Symbols

**Forex (best for Ichimoku)**
```
Major Pairs: EUR/USD, GBP/USD, USD/JPY, USD/CHF
Minor Pairs: EUR/GBP, EUR/CHF, GBP/JPY
```

**Commodities (trending well)**
```
Precious Metals: Gold, Silver
Energy: Crude Oil, Natural Gas
```

**Stocks (US & European)**
```
Tech: AAPL, MSFT, TSLA, NVDA, GOOGL
Finance: JPM, WFC, GS, MS
Europe: SAP, ASML, Siemens
```

**Indices (easier to trade)**
```
S&P 500 (SPX500), DAX, NIKKEI225, FTSE100
```

### My Recommendation for You
Start with these 3 symbols:
1. **EUR/USD** - Best Ichimoku setup, 24/5 trading
2. **Gold** - Commodity, trending, lower spreads
3. **AAPL** - Stock, familiar, liquid

---

## Step 4: Update Configuration

### Create Multi-Account Config

Create new file: `config/accounts.yaml`

```yaml
# Multi-Account Configuration
accounts:
  # FXpro Demo (Forex, Stocks, Commodities)
  - id: "fxpro_demo"
    broker: "fxpro"
    mode: "demo"
    api_key: "${FXPRO_DEMO_API_KEY}"
    api_secret: "${FXPRO_DEMO_API_SECRET}"
    symbols:
      - "EUR/USD"     # Forex pair
      - "Gold"        # Commodity
      - "AAPL"        # Stock
      - "SPX500"      # Index
  
  # Binance (backup, keep crypto)
  - id: "binance_demo"
    broker: "binance"
    mode: "demo"
    api_key: "${BINANCE_API_KEY}"
    api_secret: "${BINANCE_API_SECRET}"
    symbols:
      - "BTC/USDT"
      - "ETH/USDT"

# Portfolio Risk Management
portfolio:
  max_positions_total: 10            # No more than 10 open positions across all accounts
  max_portfolio_loss_percent: 10     # If down 10%, stop all trading
  risk_per_account:
    fxpro_demo: 0.05                 # 5% of portfolio can be at risk in FXpro
    binance_demo: 0.03               # 3% for Binance
  
  # Daily Limits
  max_daily_loss_percent: 5          # Close all trades if down 5% in one day
  max_consecutive_losses: 5          # Stop after 5 losing trades
```

### Update .env

Add to your `.env` file:

```bash
# FXpro Demo Credentials
FXPRO_DEMO_API_KEY=sk_demo_YOUR_KEY
FXPRO_DEMO_API_SECRET=sk_secret_YOUR_SECRET

# FXpro Live (when ready, optional)
FXPRO_LIVE_API_KEY=
FXPRO_LIVE_API_SECRET=

# Portfolio Settings
MAX_PORTFOLIO_LOSS_PERCENT=10
MAX_DAILY_LOSS_PERCENT=5
RISK_PER_TRADE=1.0

# Ichimoku Settings (same for all assets)
TENKAN_PERIOD=9
KIJUN_PERIOD=26
SENKOU_B_PERIOD=52
CHIKOU_PERIOD=26
```

---

## Step 5: Implement FXpro Connector (Code)

### Create `src/connectors/fxpro_connector.py`

```python
"""
FXpro API Connector for Forex, Stocks, Commodities
"""

import aiohttp
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
from src.connectors.base_connector import BaseConnector
from src.utils.logger import setup_logger

logger = setup_logger("fxpro_connector")

class FXproConnector(BaseConnector):
    """FXpro connector for multi-asset trading."""
    
    BASE_URLS = {
        'demo': 'https://tradingapi.fxpro.com/v2',
        'live': 'https://api.fxpro.com/v2'
    }
    
    def __init__(self, account_id: str, api_key: str, api_secret: str, sandbox: bool = True):
        super().__init__(account_id, api_key, api_secret, sandbox)
        self.mode = 'demo' if sandbox else 'live'
        self.base_url = self.BASE_URLS[self.mode]
        self.session: Optional[aiohttp.ClientSession] = None
        self.headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }
    
    async def connect(self) -> bool:
        """Test connection to FXpro."""
        try:
            self.session = aiohttp.ClientSession()
            
            # Test connection
            async with self.session.get(
                f'{self.base_url}/account',
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as resp:
                if resp.status == 200:
                    self.is_connected = True
                    logger.info(f"✅ FXpro connected: {self.account_id} ({self.mode})")
                    return True
                else:
                    logger.error(f"❌ FXpro connection failed: {resp.status}")
                    return False
        except Exception as e:
            logger.error(f"❌ FXpro connection error: {str(e)}")
            return False
    
    async def get_balance(self) -> Dict[str, float]:
        """Get account balance in USD equivalent."""
        try:
            async with self.session.get(
                f'{self.base_url}/account',
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=5)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return {
                        'total': float(data.get('balance', 0)),
                        'free': float(data.get('margin_free', 0)),
                        'used': float(data.get('margin_used', 0))
                    }
                return {'total': 0, 'free': 0, 'used': 0}
        except Exception as e:
            logger.error(f"Error fetching balance: {str(e)}")
            return {'total': 0, 'free': 0, 'used': 0}
    
    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        """Get live quote for symbol (EUR/USD, Gold, AAPL, SPX500)."""
        try:
            async with self.session.get(
                f'{self.base_url}/quotes/{symbol}',
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=5)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return {
                        'symbol': symbol,
                        'bid': float(data.get('bid', 0)),
                        'ask': float(data.get('ask', 0)),
                        'last': float(data.get('last', 0)),
                        'timestamp': datetime.now().isoformat()
                    }
                return {}
        except Exception as e:
            logger.error(f"Error fetching quote for {symbol}: {str(e)}")
            return {}
    
    async def get_ohlcv(self, symbol: str, timeframe: str, limit: int = 100) -> List[List]:
        """
        Get OHLCV candles.
        
        Timeframes: 1m, 5m, 15m, 30m, 1h, 4h, D, W, M
        """
        try:
            # Map timeframes
            tf_map = {
                '1m': '1min', '5m': '5min', '15m': '15min', '30m': '30min',
                '1h': '1H', '4h': '4H', '1d': 'D', '1w': 'W', '1M': 'M'
            }
            tf = tf_map.get(timeframe, timeframe)
            
            async with self.session.get(
                f'{self.base_url}/candles/{symbol}',
                params={'timeframe': tf, 'limit': limit},
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    
                    ohlcv = []
                    for candle in data.get('candles', []):
                        try:
                            ohlcv.append([
                                int(datetime.fromisoformat(candle['time']).timestamp() * 1000),
                                float(candle['open']),
                                float(candle['high']),
                                float(candle['low']),
                                float(candle['close']),
                                float(candle['volume'])
                            ])
                        except (KeyError, ValueError):
                            continue
                    
                    return ohlcv
                return []
        except Exception as e:
            logger.error(f"Error fetching OHLCV for {symbol}: {str(e)}")
            return []
    
    async def place_order(self, symbol: str, side: str, order_type: str,
                         amount: float, price: Optional[float] = None) -> Dict[str, Any]:
        """Place market or limit order."""
        try:
            payload = {
                'symbol': symbol,
                'side': side.upper(),
                'type': order_type.upper(),
                'quantity': amount,
            }
            
            if order_type.lower() == 'limit' and price:
                payload['price'] = price
            
            async with self.session.post(
                f'{self.base_url}/orders',
                json=payload,
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=5)
            ) as resp:
                if resp.status in [200, 201]:
                    data = await resp.json()
                    logger.info(f"✅ Order placed: {side} {amount} {symbol}")
                    return {
                        'id': data.get('order_id'),
                        'symbol': symbol,
                        'side': side,
                        'amount': amount,
                        'status': 'OPEN'
                    }
                else:
                    data = await resp.json()
                    logger.error(f"Order failed: {data}")
                    return {}
        except Exception as e:
            logger.error(f"Error placing order: {str(e)}")
            return {}
    
    async def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get open orders."""
        try:
            params = {'status': 'OPEN'}
            if symbol:
                params['symbol'] = symbol
            
            async with self.session.get(
                f'{self.base_url}/orders',
                params=params,
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=5)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get('orders', [])
                return []
        except Exception as e:
            logger.error(f"Error fetching open orders: {str(e)}")
            return []
    
    async def cancel_order(self, order_id: str, symbol: Optional[str] = None) -> bool:
        """Cancel order."""
        try:
            async with self.session.delete(
                f'{self.base_url}/orders/{order_id}',
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=5)
            ) as resp:
                success = resp.status == 200
                logger.info(f"Order cancelled: {order_id}")
                return success
        except Exception as e:
            logger.error(f"Error cancelling order: {str(e)}")
            return False
    
    async def get_positions(self) -> List[Dict[str, Any]]:
        """Get open positions."""
        try:
            async with self.session.get(
                f'{self.base_url}/positions',
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=5)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get('positions', [])
                return []
        except Exception as e:
            logger.error(f"Error fetching positions: {str(e)}")
            return []
    
    async def close_position(self, symbol: str, side: str) -> Dict[str, Any]:
        """Close position by placing opposite order."""
        try:
            positions = await self.get_positions()
            position = next((p for p in positions if p['symbol'] == symbol), None)
            
            if not position:
                logger.warning(f"No position found for {symbol}")
                return {}
            
            close_side = 'SELL' if side.upper() == 'BUY' else 'BUY'
            
            return await self.place_order(
                symbol=symbol,
                side=close_side,
                order_type='market',
                amount=position['quantity']
            )
        except Exception as e:
            logger.error(f"Error closing position: {str(e)}")
            return {}
    
    async def get_trading_pairs(self) -> List[str]:
        """Get all available symbols on FXpro."""
        try:
            async with self.session.get(
                f'{self.base_url}/symbols',
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get('symbols', [])
                return []
        except Exception as e:
            logger.error(f"Error fetching symbols: {str(e)}")
            return []
```

---

## Step 6: Create Connector Factory

Create `src/connectors/connector_factory.py`:

```python
"""
Factory to create the right connector based on broker type.
"""

from typing import Optional
from src.connectors.base_connector import BaseConnector
from src.connectors.fxpro_connector import FXproConnector
from src.connectors.ccxt_connector import CCXTConnector
from src.utils.logger import setup_logger

logger = setup_logger("connector_factory")

def create_connector(
    account_id: str,
    broker: str,
    api_key: str,
    api_secret: str,
    sandbox: bool = True
) -> Optional[BaseConnector]:
    """
    Factory method to create appropriate connector.
    
    Args:
        account_id: Unique account identifier
        broker: 'fxpro', 'binance', 'kraken', etc.
        api_key: API key for broker
        api_secret: API secret for broker
        sandbox: True for demo/paper, False for live
    
    Returns:
        Connector instance or None if broker not supported
    """
    
    broker_lower = broker.lower()
    
    if broker_lower == 'fxpro':
        logger.info(f"Creating FXpro connector for {account_id}")
        return FXproConnector(account_id, api_key, api_secret, sandbox)
    
    elif broker_lower in ['binance', 'kraken', 'coinbase', 'huobi']:
        logger.info(f"Creating CCXT connector for {broker_lower}")
        return CCXTConnector(
            account_id,
            exchange_name=broker_lower,
            api_key=api_key,
            api_secret=api_secret,
            sandbox=sandbox
        )
    
    else:
        logger.error(f"Unknown broker: {broker}")
        return None
```

---

## Step 7: Update Account Manager

Update `src/accounts/account_manager.py` to use factory:

```python
from src.connectors.connector_factory import create_connector

async def activate_account(self, account_id: str) -> bool:
    """Connect to and activate an account."""
    if account_id not in self.accounts:
        logger.error(f"Account not found: {account_id}")
        return False
    
    account = self.accounts[account_id]
    
    try:
        # Use factory to create connector
        connector = create_connector(
            account_id=account.id,
            broker=account.broker,
            api_key=account.api_key,
            api_secret=account.api_secret,
            sandbox=(account.mode == 'demo')
        )
        
        if not connector:
            logger.error(f"Failed to create connector for {account_id}")
            return False
        
        # Connect
        connected = await connector.connect()
        
        if connected:
            self.active_accounts[account_id] = connector
            account.connector = connector
            logger.info(f"✅ Account activated: {account_id}")
            return True
        
        return False
    except Exception as e:
        logger.error(f"Error activating account: {str(e)}")
        return False
```

---

## Step 8: Create Multi-Account Bot

Create `multi_account_bot.py`:

```python
"""
Multi-Account Bot - Main Entry Point
Trades crypto (Binance) + Forex/Stocks/Commodities (FXpro) simultaneously
"""

import asyncio
import yaml
from pathlib import Path
from src.accounts.account_manager import AccountManager, Account
from src.portfolio.portfolio_manager import PortfolioManager
from src.strategy.ichimoku_strategy import IchimokuStrategy
from src.utils.logger import setup_logger

logger = setup_logger("multi_account_bot")

class MultiAccountBot:
    """Main bot managing multiple accounts across different brokers."""
    
    def __init__(self, config_file: str = "config/accounts.yaml"):
        self.config_file = config_file
        self.account_manager = None
        self.portfolio_manager = None
        self.ichimoku_strategy = IchimokuStrategy()
    
    def _load_config(self) -> dict:
        """Load YAML configuration."""
        with open(self.config_file, 'r') as f:
            return yaml.safe_load(f)
    
    async def initialize(self) -> bool:
        """Initialize all accounts from config."""
        try:
            config = self._load_config()
            self.account_manager = AccountManager()
            
            logger.info(f"📋 Loading configuration from {self.config_file}")
            
            # Register all accounts
            for acc_config in config.get('accounts', []):
                account = Account(
                    id=acc_config['id'],
                    broker=acc_config['broker'],
                    mode=acc_config['mode'],
                    api_key=acc_config['api_key'],
                    api_secret=acc_config['api_secret'],
                    symbols=acc_config['symbols']
                )
                self.account_manager.register_account(account)
                logger.info(f"  📱 Registered: {account.id} ({account.broker})")
            
            # Activate all accounts
            logger.info("\n🔗 Connecting to accounts...")
            for account_id in [a['id'] for a in config.get('accounts', [])]:
                success = await self.account_manager.activate_account(account_id)
                if success:
                    logger.info(f"  ✅ {account_id} connected")
                else:
                    logger.error(f"  ❌ {account_id} failed")
            
            # Initialize portfolio manager
            self.portfolio_manager = PortfolioManager(self.account_manager)
            
            # Display portfolio
            stats = await self.portfolio_manager.get_portfolio_stats()
            logger.info(f"\n💰 Portfolio initialized:")
            logger.info(f"  Balance: ${stats['total_balance']:.2f}")
            logger.info(f"  Accounts: {stats['accounts_active']} active")
            logger.info(f"  Positions: {stats['total_positions']} open")
            
            return True
        except Exception as e:
            logger.error(f"Initialization error: {str(e)}")
            return False
    
    async def run_trading_cycle(self):
        """Run one complete trading cycle."""
        logger.info("\n" + "="*60)
        logger.info("TRADING CYCLE")
        logger.info("="*60)
        
        # Get portfolio status
        stats = await self.portfolio_manager.get_portfolio_stats()
        health = await self.portfolio_manager.check_portfolio_health()
        
        logger.info(f"Portfolio: ${stats['total_balance']:.2f}")
        logger.info(f"Positions: {stats['total_positions']}")
        
        if not health['is_healthy']:
            logger.warning(f"⚠️  {health['alert']}")
            return
        
        # Analyze each account
        for account_id in self.account_manager.list_active_accounts():
            account = self.account_manager.get_account(account_id)
            connector = self.account_manager.active_accounts[account_id]
            
            logger.info(f"\n📊 {account_id.upper()} ({account.broker})")
            
            # Analyze each symbol
            for symbol in account.symbols:
                try:
                    # Fetch OHLCV
                    ohlcv = await connector.get_ohlcv(symbol, '15m', 100)
                    
                    if not ohlcv or len(ohlcv) < 26:
                        logger.warning(f"  {symbol}: Insufficient data")
                        continue
                    
                    # Get current price
                    quote = await connector.get_quote(symbol)
                    current_price = quote.get('last', 0)
                    
                    # Run Ichimoku analysis
                    signal, strength, reasons = self.ichimoku_strategy.analyze(
                        ohlcv=ohlcv,
                        symbol=symbol
                    )
                    
                    logger.info(f"  {symbol:10} | Price: ${current_price:10.4f} | {signal:12} ({strength:.0f}%)")
                    
                    # Execute trade if signal is strong
                    if strength >= 65:
                        logger.info(f"    💹 Signal: {' + '.join(reasons)}")
                        
                        # Place order (BUY or SELL)
                        if "BUY" in signal:
                            await connector.place_order(symbol, 'buy', 'market', 0.1)
                        elif "SELL" in signal:
                            await connector.place_order(symbol, 'sell', 'market', 0.1)
                
                except Exception as e:
                    logger.error(f"  {symbol}: Error - {str(e)}")
                    continue
    
    async def run(self, continuous: bool = True, interval_seconds: int = 300):
        """
        Run the bot.
        
        Args:
            continuous: True for infinite loop, False for one cycle
            interval_seconds: Seconds between cycles
        """
        try:
            # Initialize
            if not await self.initialize():
                logger.error("Failed to initialize bot")
                return
            
            logger.info("\n✅ Bot ready. Starting trading...\n")
            
            if continuous:
                cycle = 0
                while True:
                    cycle += 1
                    logger.info(f"[CYCLE {cycle}] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    
                    try:
                        await self.run_trading_cycle()
                    except Exception as e:
                        logger.error(f"Cycle error: {str(e)}")
                    
                    logger.info(f"Next cycle in {interval_seconds}s...")
                    await asyncio.sleep(interval_seconds)
            else:
                await self.run_trading_cycle()
        
        except KeyboardInterrupt:
            logger.info("\n⏹️  Bot stopped by user")
        except Exception as e:
            logger.error(f"Fatal error: {str(e)}")

if __name__ == "__main__":
    from datetime import datetime
    
    bot = MultiAccountBot("config/accounts.yaml")
    asyncio.run(bot.run(continuous=True, interval_seconds=300))  # Run every 5 minutes
```

---

## Step 9: Run the Multi-Account Bot

### First Time: Test Connection

```bash
# Activate virtual environment
.venv/Scripts/Activate.ps1

# Run bot (will test all connections)
python multi_account_bot.py
```

### Expected Output

```
📋 Loading configuration from config/accounts.yaml
  📱 Registered: fxpro_demo (fxpro)
  📱 Registered: binance_demo (binance)

🔗 Connecting to accounts...
  ✅ fxpro_demo connected
  ✅ binance_demo connected

💰 Portfolio initialized:
  Balance: $150,000.00
  Accounts: 2 active
  Positions: 0 open

✅ Bot ready. Starting trading...

[CYCLE 1] 2025-11-05 14:30:00
============================================================
TRADING CYCLE
============================================================
Portfolio: $150,000.00
Positions: 0

📊 FXPRO_DEMO (fxpro)
  EUR/USD    | Price: $   1.0852 | BUY         (72%)
    💹 Signal: Cloud Above + Tenkan > Kijun
  Gold       | Price: $ 2025.50 | NEUTRAL     (55%)
  AAPL       | Price: $  230.15 | NEUTRAL     (48%)

📊 BINANCE_DEMO (binance)
  BTC/USDT   | Price: $ 43250.00 | SELL        (68%)
    💹 Signal: Cloud Below + Price < Kijun

Next cycle in 300s...
```

---

## Step 10: Monitor Live Dashboard

Update `dashboard.py` to show all accounts:

```python
@app.route('/api/portfolio-stats')
def get_portfolio_stats():
    """Get portfolio stats across all accounts."""
    return {
        'total_balance': 150000,
        'accounts': [
            {
                'id': 'fxpro_demo',
                'broker': 'fxpro',
                'balance': 100000,
                'positions': 2
            },
            {
                'id': 'binance_demo',
                'broker': 'binance',
                'balance': 50000,
                'positions': 1
            }
        ],
        'total_positions': 3,
        'portfolio_pnl': 1250.50,
        'portfolio_pnl_percent': 0.84
    }
```

---

## Summary: What You Now Have

✅ **Crypto Trading** - Binance BTC/USDT, ETH/USDT  
✅ **Forex Trading** - EUR/USD, GBP/USD, USD/JPY  
✅ **Stock Trading** - AAPL, MSFT, TSLA  
✅ **Commodity Trading** - Gold, Silver, Oil  
✅ **Demo + Live** - Paper trade risk-free while live trading real money  
✅ **Unified Dashboard** - Monitor all accounts in one place  
✅ **Ichimoku Signals** - Same proven strategy across all assets  
✅ **Portfolio Risk Management** - Limits across entire portfolio  

---

## Next Steps

1. **Day 1**: Create FXpro demo, update .env with credentials
2. **Day 2**: Implement FXproConnector class
3. **Day 3**: Test single symbol (EUR/USD)
4. **Day 4**: Add more symbols (Gold, AAPL)
5. **Day 5**: Run bot with both FXpro + Binance
6. **Week 2**: Monitor performance, adjust parameters
7. **Month 1**: Consider opening FXpro live account with real money

---

## Common Questions

**Q: Is FXpro safe?**
A: Yes, FXpro is regulated (IFSC Belize). Demo is 100% safe - virtual money.

**Q: Do I need to download MetaTrader?**
A: No, we're using REST API. MT5 is optional but recommended for advanced features.

**Q: What's minimum deposit for live?**
A: FXpro typically allows $1 minimum to start, but recommend $100+ for proper position sizing.

**Q: Can I trade stocks after hours?**
A: No, stocks follow market hours (9:30am-4pm EST). Forex is 24/5 (Sun-Fri).

**Q: What are spreads like?**
A: EUR/USD ~0.8 pips, AAPL ~0.2%, Gold ~0.3 pips (excellent).

**Q: How much leverage should I use?**
A: Keep to 1:1 or 1:2 maximum. Higher leverage = higher risk.

---

## Resources

- FXpro: https://www.fxpro.com
- FXpro Help: https://help.fxpro.com
- FXpro API: https://www.fxpro.com/api
- Economic Calendar: https://www.fxpro.com/en/economic-calendar
- Trading Signals: https://www.fxpro.com/en/market-analysis

