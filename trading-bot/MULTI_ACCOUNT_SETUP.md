# Multi-Account Trading Bot Setup Guide

## Overview

This guide explains how to extend the current Ichimoku bot to support:
- **Multiple trading accounts** (FXpro, Binance, Kraken, etc.)
- **Multiple asset classes** (Crypto, Stocks, Forex, Commodities)
- **Demo and Live modes** for each account
- **Portfolio-level risk management** across all accounts

---

## Current Architecture

### Single Account Setup (Current)
```
Bot Configuration (.env)
    ↓
Exchange Connector (CCXT wrapper)
    ↓
Single Exchange (Binance)
    ↓
Trading Bot
    ↓
One Trading Pair (BTC/USDT)
```

### Target: Multi-Account Architecture
```
Portfolio Manager
    ├── Account #1: FXpro (Demo)
    │   ├── EUR/USD (Forex)
    │   ├── Apple (Stock)
    │   └── Gold (Commodity)
    │
    ├── Account #2: FXpro (Live)
    │   ├── BTC/USD (Crypto)
    │   └── ETH/USD (Crypto)
    │
    ├── Account #3: Binance (Paper)
    │   └── BTC/USDT (Crypto)
    │
    └── Account #4: Kraken (Live)
        └── SOL/USD (Crypto)
```

---

## Part 1: Understanding FXpro Integration

### FXpro Account Types

**1. Demo Account**
- Paper trading with virtual money ($100,000 or custom)
- Real market prices
- All asset classes available
- No real funds at risk

**2. Live Account**
- Real trading with real money
- Same platform, actual execution
- Full leverage available (if enabled)
- Real P&L

### FXpro Trading Assets Available

**Forex (100+ pairs)**
- EUR/USD, GBP/USD, USD/JPY, etc.
- Major, minor, exotic pairs

**Stocks (500+)**
- US stocks: AAPL, MSFT, TSLA, etc.
- European stocks: ASML, SAP, etc.
- Real-time pricing

**Crypto (30+)**
- BTC, ETH, XRP, SOL, etc.
- 24/5 trading

**Commodities (20+)**
- Gold, Silver, Oil, Natural Gas, Coffee
- Standard contract sizes

**Indices**
- S&P 500, DAX, Nikkei 225
- Real-time futures data

---

## Part 2: Architectural Changes Needed

### File Structure to Add

```
trading-bot/
├── src/
│   ├── accounts/
│   │   ├── __init__.py
│   │   ├── account_manager.py       # NEW: Manage multiple accounts
│   │   ├── account_config.py        # NEW: Account configuration schema
│   │   └── account_state.py         # NEW: Track account state, balance, positions
│   │
│   ├── connectors/                  # REFACTOR: From exchange/
│   │   ├── __init__.py
│   │   ├── base_connector.py        # Abstract base class
│   │   ├── ccxt_connector.py        # CCXT exchanges (crypto)
│   │   ├── fxpro_connector.py       # NEW: FXpro API wrapper
│   │   ├── mt5_connector.py         # NEW: MetaTrader5 (stocks, forex, commodities)
│   │   └── connector_factory.py     # NEW: Factory to create correct connector
│   │
│   ├── portfolio/
│   │   ├── __init__.py
│   │   ├── portfolio_manager.py     # NEW: Manage all accounts as one portfolio
│   │   ├── risk_allocator.py        # NEW: Allocate risk across accounts
│   │   └── portfolio_stats.py       # NEW: Calculate portfolio-wide metrics
│   │
│   ├── strategies/                  # REFACTOR: From strategy/
│   │   ├── __init__.py
│   │   ├── base_strategy.py         # Abstract strategy class
│   │   ├── ichimoku_strategy.py     # Current Ichimoku strategy
│   │   └── multi_asset_strategy.py  # NEW: Asset-specific strategy logic
│   │
│   └── config/
│       ├── accounts.yaml            # NEW: Account definitions (YAML)
│       └── portfolio.yaml           # NEW: Portfolio risk settings
│
├── config/
│   ├── accounts.example.yaml        # NEW: Example multi-account config
│   └── portfolio.example.yaml       # NEW: Example portfolio config
│
├── .env.multi                       # NEW: Multi-account environment
└── multi_account_bot.py             # NEW: Main entry for multi-account
```

---

## Part 3: Implementation Steps

### Step 1: Create Base Connector Interface

Create `src/connectors/base_connector.py`:

```python
"""
Abstract base class for all trading connectors.
Defines common interface for crypto, forex, stocks, commodities.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from datetime import datetime

class BaseConnector(ABC):
    """
    Abstract base connector for all trading platforms.
    
    Implementations:
    - CCXTConnector (Binance, Kraken, Coinbase, etc.)
    - FXproConnector (Forex, Stocks, Commodities)
    - MT5Connector (MetaTrader 5 for advanced forex/stocks)
    """
    
    def __init__(self, account_id: str, api_key: str, api_secret: str, 
                 sandbox: bool = False):
        self.account_id = account_id
        self.api_key = api_key
        self.api_secret = api_secret
        self.sandbox = sandbox
        self.is_connected = False
    
    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to exchange/broker."""
        pass
    
    @abstractmethod
    async def get_balance(self) -> Dict[str, float]:
        """Get account balance. Returns {'total': 100000, 'free': 95000, 'used': 5000}"""
        pass
    
    @abstractmethod
    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        """Get current price quote. Returns {'symbol': 'EUR/USD', 'bid': 1.0850, 'ask': 1.0855, 'last': 1.0852}"""
        pass
    
    @abstractmethod
    async def get_ohlcv(self, symbol: str, timeframe: str, limit: int = 100) -> List[List]:
        """Get OHLCV candlestick data."""
        pass
    
    @abstractmethod
    async def place_order(self, symbol: str, side: str, order_type: str, 
                         amount: float, price: Optional[float] = None) -> Dict[str, Any]:
        """
        Place an order.
        
        Args:
            symbol: 'EUR/USD', 'BTC/USD', 'AAPL', etc.
            side: 'buy' or 'sell'
            order_type: 'market' or 'limit'
            amount: Amount to trade
            price: Limit price if order_type='limit'
        """
        pass
    
    @abstractmethod
    async def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get list of open orders."""
        pass
    
    @abstractmethod
    async def cancel_order(self, order_id: str, symbol: Optional[str] = None) -> bool:
        """Cancel an order."""
        pass
    
    @abstractmethod
    async def get_positions(self) -> List[Dict[str, Any]]:
        """Get list of open positions with entry price, current price, P&L."""
        pass
    
    @abstractmethod
    async def close_position(self, symbol: str, side: str) -> Dict[str, Any]:
        """Close a position."""
        pass
    
    @abstractmethod
    async def get_trading_pairs(self) -> List[str]:
        """Get list of available trading symbols."""
        pass
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information."""
        return {
            'account_id': self.account_id,
            'platform': self.__class__.__name__,
            'sandbox': self.sandbox,
            'connected': self.is_connected
        }
```

---

### Step 2: Create FXpro Connector

Create `src/connectors/fxpro_connector.py`:

```python
"""
FXpro API Connector for trading Forex, Stocks, Commodities, Indices.
Supports both demo and live accounts.
"""

import aiohttp
from typing import Dict, List, Optional, Any
from datetime import datetime
from src.connectors.base_connector import BaseConnector
from src.utils.logger import setup_logger

logger = setup_logger("fxpro_connector")

class FXproConnector(BaseConnector):
    """
    FXpro connector for Forex, Stocks, Commodities, and Indices trading.
    
    Note: FXpro uses REST API (not WebSocket in free tier).
    For production, consider:
    - FXpro Web API (REST)
    - MetaTrader 5 integration (recommended for advanced features)
    - FIX protocol (enterprise)
    """
    
    BASE_URLS = {
        'sandbox': 'https://tradingapi.fxpro.com/v2',
        'live': 'https://api.fxpro.com/v2'
    }
    
    def __init__(self, account_id: str, api_key: str, api_secret: str,
                 sandbox: bool = True):
        super().__init__(account_id, api_key, api_secret, sandbox)
        self.base_url = self.BASE_URLS['sandbox'] if sandbox else self.BASE_URLS['live']
        self.session: Optional[aiohttp.ClientSession] = None
        self.headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }
    
    async def connect(self) -> bool:
        """Establish connection to FXpro."""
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
                    logger.info(f"FXpro connected: {self.account_id} (sandbox={self.sandbox})")
                    return True
                else:
                    logger.error(f"FXpro connection failed: {resp.status}")
                    return False
        except Exception as e:
            logger.error(f"FXpro connection error: {str(e)}")
            return False
    
    async def get_balance(self) -> Dict[str, float]:
        """Get account balance."""
        try:
            async with self.session.get(
                f'{self.base_url}/account',
                headers=self.headers
            ) as resp:
                data = await resp.json()
                return {
                    'total': float(data.get('balance', 0)),
                    'free': float(data.get('margin_free', 0)),
                    'used': float(data.get('margin_used', 0))
                }
        except Exception as e:
            logger.error(f"Error fetching balance: {str(e)}")
            return {'total': 0, 'free': 0, 'used': 0}
    
    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        """Get current price quote for symbol."""
        try:
            async with self.session.get(
                f'{self.base_url}/quotes/{symbol}',
                headers=self.headers
            ) as resp:
                data = await resp.json()
                return {
                    'symbol': symbol,
                    'bid': float(data.get('bid', 0)),
                    'ask': float(data.get('ask', 0)),
                    'last': float(data.get('last', 0)),
                    'timestamp': datetime.now().isoformat()
                }
        except Exception as e:
            logger.error(f"Error fetching quote for {symbol}: {str(e)}")
            return {}
    
    async def get_ohlcv(self, symbol: str, timeframe: str, limit: int = 100) -> List[List]:
        """
        Get OHLCV candles.
        
        Timeframe mapping:
        - '1m', '5m', '15m', '30m', '1h', '4h', 'D', 'W', 'M'
        """
        try:
            # Convert 15m -> 15min, 1h -> 1H, etc.
            tf_map = {
                '1m': '1min', '5m': '5min', '15m': '15min', '30m': '30min',
                '1h': '1H', '4h': '4H', '1d': 'D', '1w': 'W', '1M': 'M'
            }
            tf = tf_map.get(timeframe, timeframe)
            
            async with self.session.get(
                f'{self.base_url}/candles/{symbol}',
                params={'timeframe': tf, 'limit': limit},
                headers=self.headers
            ) as resp:
                data = await resp.json()
                
                ohlcv = []
                for candle in data.get('candles', []):
                    ohlcv.append([
                        int(datetime.fromisoformat(candle['time']).timestamp() * 1000),
                        float(candle['open']),
                        float(candle['high']),
                        float(candle['low']),
                        float(candle['close']),
                        float(candle['volume'])
                    ])
                return ohlcv
        except Exception as e:
            logger.error(f"Error fetching OHLCV for {symbol}: {str(e)}")
            return []
    
    async def place_order(self, symbol: str, side: str, order_type: str,
                         amount: float, price: Optional[float] = None) -> Dict[str, Any]:
        """Place an order on FXpro."""
        try:
            payload = {
                'symbol': symbol,
                'side': side.upper(),  # BUY or SELL
                'type': order_type.upper(),  # MARKET or LIMIT
                'quantity': amount,
            }
            
            if order_type.lower() == 'limit' and price:
                payload['price'] = price
            
            async with self.session.post(
                f'{self.base_url}/orders',
                json=payload,
                headers=self.headers
            ) as resp:
                data = await resp.json()
                
                if resp.status in [200, 201]:
                    logger.info(f"Order placed: {side} {amount} {symbol}")
                    return {
                        'id': data.get('order_id'),
                        'symbol': symbol,
                        'side': side,
                        'amount': amount,
                        'price': price,
                        'status': data.get('status', 'OPEN')
                    }
                else:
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
                headers=self.headers
            ) as resp:
                data = await resp.json()
                return data.get('orders', [])
        except Exception as e:
            logger.error(f"Error fetching open orders: {str(e)}")
            return []
    
    async def cancel_order(self, order_id: str, symbol: Optional[str] = None) -> bool:
        """Cancel an order."""
        try:
            async with self.session.delete(
                f'{self.base_url}/orders/{order_id}',
                headers=self.headers
            ) as resp:
                success = resp.status == 200
                logger.info(f"Order cancelled: {order_id} (success={success})")
                return success
        except Exception as e:
            logger.error(f"Error cancelling order: {str(e)}")
            return False
    
    async def get_positions(self) -> List[Dict[str, Any]]:
        """Get open positions."""
        try:
            async with self.session.get(
                f'{self.base_url}/positions',
                headers=self.headers
            ) as resp:
                data = await resp.json()
                return data.get('positions', [])
        except Exception as e:
            logger.error(f"Error fetching positions: {str(e)}")
            return []
    
    async def close_position(self, symbol: str, side: str) -> Dict[str, Any]:
        """Close an open position."""
        try:
            # Get position first
            positions = await self.get_positions()
            position = next((p for p in positions if p['symbol'] == symbol), None)
            
            if not position:
                logger.warning(f"No position found for {symbol}")
                return {}
            
            # Place closing order (opposite side)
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
        """Get available trading symbols."""
        # This would list all available forex, stocks, commodities
        try:
            async with self.session.get(
                f'{self.base_url}/symbols',
                headers=self.headers
            ) as resp:
                data = await resp.json()
                return data.get('symbols', [])
        except Exception as e:
            logger.error(f"Error fetching symbols: {str(e)}")
            return []
```

---

### Step 3: Create Account Manager

Create `src/accounts/account_manager.py`:

```python
"""
Manages multiple trading accounts with different connectors.
Handles account initialization, connection, state tracking.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from src.connectors.base_connector import BaseConnector
from src.connectors.fxpro_connector import FXproConnector
from src.connectors.ccxt_connector import CCXTConnector
from src.utils.logger import setup_logger

logger = setup_logger("account_manager")

@dataclass
class Account:
    """Account configuration."""
    id: str
    broker: str  # 'fxpro', 'binance', 'kraken', etc.
    mode: str    # 'demo' or 'live'
    api_key: str
    api_secret: str
    symbols: List[str]  # ['EUR/USD', 'BTC/USDT', 'AAPL']
    connector: Optional[BaseConnector] = None

class AccountManager:
    """Manages multiple accounts across different platforms."""
    
    def __init__(self):
        self.accounts: Dict[str, Account] = {}
        self.active_accounts: Dict[str, BaseConnector] = {}
    
    def register_account(self, account: Account) -> bool:
        """Register a new trading account."""
        try:
            # Create appropriate connector
            if account.broker.lower() == 'fxpro':
                connector = FXproConnector(
                    account_id=account.id,
                    api_key=account.api_key,
                    api_secret=account.api_secret,
                    sandbox=(account.mode == 'demo')
                )
            elif account.broker.lower() in ['binance', 'kraken', 'coinbase']:
                connector = CCXTConnector(
                    account_id=account.id,
                    exchange_name=account.broker,
                    api_key=account.api_key,
                    api_secret=account.api_secret,
                    sandbox=(account.mode == 'demo')
                )
            else:
                logger.error(f"Unknown broker: {account.broker}")
                return False
            
            account.connector = connector
            self.accounts[account.id] = account
            logger.info(f"Account registered: {account.id} ({account.broker} {account.mode})")
            return True
        except Exception as e:
            logger.error(f"Error registering account: {str(e)}")
            return False
    
    async def activate_account(self, account_id: str) -> bool:
        """Connect to and activate an account."""
        if account_id not in self.accounts:
            logger.error(f"Account not found: {account_id}")
            return False
        
        account = self.accounts[account_id]
        
        try:
            connected = await account.connector.connect()
            if connected:
                self.active_accounts[account_id] = account.connector
                logger.info(f"Account activated: {account_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error activating account: {str(e)}")
            return False
    
    async def deactivate_account(self, account_id: str) -> bool:
        """Disconnect an account."""
        if account_id in self.active_accounts:
            del self.active_accounts[account_id]
            logger.info(f"Account deactivated: {account_id}")
            return True
        return False
    
    def get_account(self, account_id: str) -> Optional[Account]:
        """Get account by ID."""
        return self.accounts.get(account_id)
    
    def list_accounts(self) -> List[Account]:
        """List all registered accounts."""
        return list(self.accounts.values())
    
    def list_active_accounts(self) -> List[str]:
        """List active account IDs."""
        return list(self.active_accounts.keys())
```

---

### Step 4: Create Portfolio Manager

Create `src/portfolio/portfolio_manager.py`:

```python
"""
Portfolio-level management across multiple accounts.
Aggregates balance, positions, risk metrics across all accounts.
"""

from typing import Dict, List, Optional, Any
from src.accounts.account_manager import AccountManager, Account
from src.utils.logger import setup_logger

logger = setup_logger("portfolio_manager")

class PortfolioManager:
    """Manages trading portfolio across multiple accounts."""
    
    def __init__(self, account_manager: AccountManager):
        self.account_manager = account_manager
        self.max_portfolio_loss_percent = 10.0  # Stop trading if down 10%
        self.position_allocation = {}  # Risk allocation per account
    
    async def get_portfolio_balance(self) -> Dict[str, Any]:
        """Get aggregated balance across all active accounts."""
        total_balance = 0
        total_free = 0
        total_used = 0
        account_balances = {}
        
        for account_id in self.account_manager.list_active_accounts():
            connector = self.account_manager.active_accounts[account_id]
            
            try:
                balance = await connector.get_balance()
                account_balances[account_id] = balance
                
                total_balance += balance.get('total', 0)
                total_free += balance.get('free', 0)
                total_used += balance.get('used', 0)
            except Exception as e:
                logger.error(f"Error getting balance for {account_id}: {str(e)}")
        
        return {
            'total_balance': total_balance,
            'total_free': total_free,
            'total_used': total_used,
            'account_balances': account_balances
        }
    
    async def get_portfolio_positions(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get all open positions across accounts."""
        all_positions = {}
        
        for account_id in self.account_manager.list_active_accounts():
            connector = self.account_manager.active_accounts[account_id]
            
            try:
                positions = await connector.get_positions()
                all_positions[account_id] = positions
            except Exception as e:
                logger.error(f"Error getting positions for {account_id}: {str(e)}")
        
        return all_positions
    
    async def get_portfolio_stats(self) -> Dict[str, Any]:
        """Get portfolio-wide statistics."""
        balance_info = await self.get_portfolio_balance()
        positions_info = await self.get_portfolio_positions()
        
        total_positions = sum(len(pos) for pos in positions_info.values())
        
        return {
            'total_balance': balance_info['total_balance'],
            'total_equity': balance_info['total_free'] + balance_info['total_used'],
            'total_positions': total_positions,
            'accounts_active': len(self.account_manager.list_active_accounts()),
            'accounts_total': len(self.account_manager.list_accounts()),
            'account_breakdown': balance_info['account_balances'],
            'positions_by_account': positions_info
        }
    
    def set_position_allocation(self, account_id: str, allocation_percent: float) -> bool:
        """
        Set how much of portfolio risk goes to specific account.
        
        Example: If portfolio has $100k and EUR/USD account gets 20%,
        then it can risk $20k max.
        """
        if allocation_percent < 0 or allocation_percent > 100:
            logger.error("Allocation must be between 0-100%")
            return False
        
        self.position_allocation[account_id] = allocation_percent
        logger.info(f"Position allocation set: {account_id} = {allocation_percent}%")
        return True
    
    async def check_portfolio_health(self) -> Dict[str, Any]:
        """Check if portfolio exceeds risk limits."""
        stats = await self.get_portfolio_stats()
        
        # Calculate drawdown
        initial_balance = 100000  # Should track this
        current_balance = stats['total_balance']
        drawdown_percent = ((initial_balance - current_balance) / initial_balance) * 100
        
        health_check = {
            'is_healthy': drawdown_percent < self.max_portfolio_loss_percent,
            'drawdown_percent': drawdown_percent,
            'max_allowed_loss_percent': self.max_portfolio_loss_percent,
            'alert': None
        }
        
        if drawdown_percent >= self.max_portfolio_loss_percent:
            health_check['alert'] = f"Portfolio loss ({drawdown_percent:.2f}%) exceeds max ({self.max_portfolio_loss_percent}%)"
        
        return health_check
```

---

## Part 4: Setup Instructions

### Step 1: Create FXpro Account (Demo)

1. Go to https://www.fxpro.com
2. Click "Open Account" → "Demo Account"
3. Fill in registration (takes 2 minutes)
4. Receive account details:
   - Demo Account Number
   - Login (email or username)
   - Password
   - Server

### Step 2: Get FXpro API Credentials

**Option A: Using FXpro Web API**

```yaml
# config/fxpro_demo.yaml
account_id: "fxpro_demo"
broker: "fxpro"
mode: "demo"
api_key: "YOUR_API_KEY"
api_secret: "YOUR_API_SECRET"
symbols:
  - "EUR/USD"
  - "GBP/USD"
  - "Gold"    # Commodities
  - "AAPL"    # Stocks
  - "BTC/USD" # Crypto
```

**Option B: Using MetaTrader 5 (Recommended)**

```bash
# Install MetaTrader5 Python library
pip install MetaTrader5
```

Then use MT5Connector (see alternative below).

### Step 3: Configure Multi-Account Setup

Create `.env.multi`:

```bash
# FXpro Demo Account
FXPRO_DEMO_API_KEY=your_api_key
FXPRO_DEMO_API_SECRET=your_api_secret
FXPRO_DEMO_SYMBOLS=EUR/USD,GBP/USD,Gold,AAPL,BTC/USD

# FXpro Live Account (optional, for real trading)
FXPRO_LIVE_API_KEY=your_live_api_key
FXPRO_LIVE_API_SECRET=your_live_api_secret
FXPRO_LIVE_SYMBOLS=BTC/USD,ETH/USD

# Binance Paper Trading (backup)
BINANCE_API_KEY=your_binance_key
BINANCE_API_SECRET=your_binance_secret
BINANCE_SYMBOLS=BTC/USDT,ETH/USDT

# Portfolio Settings
MAX_PORTFOLIO_LOSS_PERCENT=10
RISK_PER_ACCOUNT=1.0
MAX_POSITIONS_TOTAL=10
```

### Step 4: Create Multi-Account Configuration

Create `config/accounts.yaml`:

```yaml
accounts:
  - id: "fxpro_demo"
    broker: "fxpro"
    mode: "demo"
    api_key: "${FXPRO_DEMO_API_KEY}"
    api_secret: "${FXPRO_DEMO_API_SECRET}"
    symbols:
      - "EUR/USD"
      - "GBP/USD"
      - "Gold"
      - "AAPL"
      - "BTC/USD"
    
  - id: "fxpro_live"
    broker: "fxpro"
    mode: "live"
    api_key: "${FXPRO_LIVE_API_KEY}"
    api_secret: "${FXPRO_LIVE_API_SECRET}"
    symbols:
      - "BTC/USD"
      - "ETH/USD"
    
  - id: "binance_paper"
    broker: "binance"
    mode: "demo"
    api_key: "${BINANCE_API_KEY}"
    api_secret: "${BINANCE_API_SECRET}"
    symbols:
      - "BTC/USDT"
      - "ETH/USDT"

portfolio:
  max_positions_total: 10
  max_portfolio_loss_percent: 10
  risk_per_account:
    fxpro_demo: 0.05      # 5% of portfolio
    fxpro_live: 0.10      # 10% of portfolio
    binance_paper: 0.03   # 3% of portfolio
```

---

## Part 5: Multi-Account Bot Implementation

Create `multi_account_bot.py`:

```python
"""
Multi-Account Trading Bot - Main Entry Point
Orchestrates trading across multiple accounts (Crypto, Forex, Stocks, Commodities)
"""

import asyncio
import yaml
from src.accounts.account_manager import AccountManager, Account
from src.portfolio.portfolio_manager import PortfolioManager
from src.utils.logger import setup_logger
from src.indicators.ichimoku import IchimokuIndicator

logger = setup_logger("multi_account_bot")

class MultiAccountBot:
    """Main trading bot managing multiple accounts."""
    
    def __init__(self, config_file: str):
        self.config = self._load_config(config_file)
        self.account_manager = AccountManager()
        self.portfolio_manager = None
        self.ichimoku = IchimokuIndicator()
    
    def _load_config(self, config_file: str) -> dict:
        """Load YAML configuration."""
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)
    
    async def initialize(self) -> bool:
        """Initialize all accounts."""
        logger.info("Initializing Multi-Account Bot...")
        
        # Register all accounts
        for account_config in self.config['accounts']:
            account = Account(**account_config)
            self.account_manager.register_account(account)
        
        # Activate accounts
        for account_id in [acc['id'] for acc in self.config['accounts']]:
            await self.account_manager.activate_account(account_id)
        
        # Initialize portfolio manager
        self.portfolio_manager = PortfolioManager(self.account_manager)
        
        # Display portfolio
        stats = await self.portfolio_manager.get_portfolio_stats()
        logger.info(f"Portfolio initialized: ${stats['total_balance']:.2f} across {stats['accounts_active']} accounts")
        
        return True
    
    async def run(self):
        """Run multi-account trading loop."""
        try:
            await self.initialize()
            
            # Main trading loop
            cycle = 0
            while True:
                cycle += 1
                logger.info(f"\n=== CYCLE {cycle} ===")
                
                # Get portfolio stats
                stats = await self.portfolio_manager.get_portfolio_stats()
                logger.info(f"Portfolio: ${stats['total_balance']:.2f} | Positions: {stats['total_positions']}")
                
                # Check portfolio health
                health = await self.portfolio_manager.check_portfolio_health()
                if not health['is_healthy']:
                    logger.warning(f"⚠️  {health['alert']}")
                    break
                
                # Analyze each account
                for account_id in self.account_manager.list_active_accounts():
                    account = self.account_manager.get_account(account_id)
                    logger.info(f"\nAnalyzing {account_id} ({account.broker})...")
                    
                    # Analyze each symbol
                    for symbol in account.symbols:
                        # Fetch data
                        connector = self.account_manager.active_accounts[account_id]
                        ohlcv = await connector.get_ohlcv(symbol, '15m', 100)
                        
                        if not ohlcv:
                            continue
                        
                        # Analyze with Ichimoku
                        # TODO: Convert to DataFrame, run Ichimoku, generate signal
                        
                        logger.info(f"  {symbol}: [Signal analysis]")
                
                # Wait before next cycle
                await asyncio.sleep(300)  # 5 minutes
        
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        except Exception as e:
            logger.error(f"Fatal error: {str(e)}")

if __name__ == "__main__":
    bot = MultiAccountBot("config/accounts.yaml")
    asyncio.run(bot.run())
```

---

## Part 6: Comparison - Single vs Multi-Account

| Feature | Single Account (Current) | Multi-Account |
|---------|--------------------------|---------------|
| Exchange | 1 (Binance) | 5+ (FXpro, Binance, Kraken) |
| Assets | Crypto only | Crypto + Forex + Stocks + Commodities |
| Mode | Paper or Live | Both demo AND live simultaneously |
| Symbols | 1 pair (BTC/USDT) | 10+ across all accounts |
| Risk Management | Per-account | Portfolio-wide |
| Data Flow | Simple | Complex, multi-threaded |

---

## Part 7: FXpro-Specific Features

### Demo Account Advantages
- **No real money at risk** - perfect for testing
- **Real market data** - accurate signal testing
- **All asset classes** - try stocks, forex, commodities
- **Instant account opening** - 2 minutes
- **Free** - unlimited demo accounts

### Trading on FXpro
- **Leverage available** - up to 1:500 (risky!)
- **Spreads** - EUR/USD ~0.8 pips (competitive)
- **No commission** - spreads only
- **Multiple timeframes** - 15m, 1h, 4h, daily, weekly
- **News & Analysis** - built-in economic calendar

### Multi-Asset Strategy

Once connected to FXpro, you can trade:

```
Forex (100+ pairs)
├── Majors: EUR/USD, GBP/USD, USD/JPY
├── Minors: EUR/GBP, EUR/CHF, GBP/JPY
└── Exotics: USD/ZAR, USD/CNY, USD/INR

Stocks (500+)
├── US Tech: AAPL, MSFT, TSLA, AMZN
├── European: SAP, ASML, Siemens
└── ETFs: SPY, QQQ, DIA

Commodities (20+)
├── Precious: Gold, Silver, Platinum
├── Energy: Crude Oil, Natural Gas
└── Agriculture: Coffee, Cocoa, Wheat

Indices (Major)
├── S&P 500, DAX, NIKKEI 225, CAC40
└── Emerging: BSE SENSEX, Shanghai Composite

Crypto (30+)
└── BTC, ETH, XRP, SOL, ADA, etc.
```

---

## Part 8: Migration Path

### Week 1: Setup
- [ ] Create FXpro demo account
- [ ] Get API credentials
- [ ] Create `FXproConnector` class
- [ ] Test single symbol (EUR/USD)

### Week 2: Multi-Account Framework
- [ ] Create `AccountManager` class
- [ ] Refactor existing code to use `BaseConnector`
- [ ] Create `PortfolioManager`
- [ ] Test with 2 accounts (FXpro + Binance)

### Week 3: Strategy Adaptation
- [ ] Adapt Ichimoku for different timeframes
- [ ] Handle different symbol formats (EUR/USD vs BTC/USDT)
- [ ] Create asset-specific strategies
- [ ] Test with 3+ symbols per account

### Week 4: Advanced Features
- [ ] Portfolio risk allocation
- [ ] Cross-account profit taking
- [ ] Hedging strategies (if enabled)
- [ ] Performance aggregation

### Month 2: Live Trading (Optional)
- [ ] Switch FXpro to live account
- [ ] Start with small position sizes
- [ ] Monitor daily P&L
- [ ] Gradually increase leverage

---

## Part 9: Risk Management for Multiple Accounts

### Portfolio-Level Limits

```python
# CRITICAL: Set these first!
MAX_PORTFOLIO_LOSS_PERCENT = 10    # Stop all trading if down 10%
MAX_POSITIONS_TOTAL = 10           # No more than 10 open positions
MAX_DAILY_LOSS_TOTAL = 5000        # Stop if lost $5k today
MAX_LEVERAGE = 2.0                 # Don't use leverage > 2x

# Per-Account Allocation
RISK_ALLOCATION = {
    "fxpro_demo": 0.05,      # 5% of portfolio equity
    "fxpro_live": 0.10,      # 10% of portfolio equity
    "binance_paper": 0.03,   # 3% of portfolio equity
}

# Account-Level Limits
MAX_DRAWDOWN_PERCENT = 15          # Max loss per account before circuit breaker
MAX_CONSECUTIVE_LOSSES = 5         # Stop after 5 losing trades
MIN_SIGNAL_STRENGTH = 60           # Only trade signals > 60%
```

### Example Risk Calculation

```
Portfolio Balance: $100,000
├── FXpro Demo: 40% = $40,000
├── FXpro Live: 50% = $50,000
└── Binance Paper: 10% = $10,000

Risk Per Trade (1% rule):
├── FXpro Demo: $40,000 × 1% = $400 max loss per trade
├── FXpro Live: $50,000 × 1% = $500 max loss per trade
└── Binance Paper: $10,000 × 1% = $100 max loss per trade

Position Size (if EUR/USD, entry 1.0850, SL 1.0800):
├── Account balance: $40,000
├── Risk: $400
├── Pip value: $10 per pip (standard)
├── Stop loss: 50 pips
├── Position size: $400 / (50 × $10) = 0.8 lot
```

---

## Summary

### What You Get

✅ **Multi-Account Support**: Trade on FXpro, Binance, Kraken simultaneously
✅ **Multi-Asset Classes**: Forex, Stocks, Crypto, Commodities in one bot
✅ **Demo + Live**: Paper trade risk-free while also live trading
✅ **Portfolio Management**: Risk allocation and monitoring across all accounts
✅ **Unified Dashboard**: Single dashboard showing all accounts
✅ **Scalable Architecture**: Easy to add more accounts/brokers

### Next Steps

1. **Choose connector**: FXpro or MetaTrader5 (recommended)
2. **Create demo account**: https://www.fxpro.com
3. **Start with single symbol**: EUR/USD on demo
4. **Expand gradually**: Add more symbols → more accounts → live trading
5. **Monitor portfolio**: Check daily P&L, win rate, drawdown

### Questions to Answer Before Implementation

1. **Capital allocation**: How much per account?
2. **Risk tolerance**: How much can you lose daily/monthly?
3. **Asset preference**: Forex? Stocks? Crypto? All?
4. **Leverage**: Use leverage or stay unleveraged?
5. **Hedging**: Want to hedge positions across accounts?

---

## Resources

- **FXpro Official**: https://www.fxpro.com/api
- **FXpro Help**: https://help.fxpro.com
- **CCXT Documentation**: https://github.com/ccxt/ccxt
- **MetaTrader5 Python**: https://github.com/khrapovs/python-mt5
- **Ichimoku Trading**: https://en.wikipedia.org/wiki/Ichimoku_Kink%C5%8D_Hy%C5%8D
