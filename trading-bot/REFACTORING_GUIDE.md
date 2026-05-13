# Refactoring Guide: Single Account → Multi-Account

**Goal**: Minimal changes to existing code to support multiple accounts and asset classes.

---

## Current vs New Architecture

### Current (Single Account)
```
.env
  ↓
Settings
  ↓
ExchangeConnector (CCXT only)
  ↓
TradingBot
```

### New (Multi-Account)
```
.env
  ↓
config/accounts.yaml
  ↓
AccountManager
  ├── FXproConnector
  ├── CCXTConnector
  └── [Future: MT5Connector]
  ↓
PortfolioManager
  ↓
MultiAccountBot
```

---

## Step-by-Step Refactoring

### Phase 1: Create Base Connector (No breaking changes)

**File**: `src/connectors/base_connector.py`

This doesn't change existing code, just provides interface for future connectors.

```python
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any

class BaseConnector(ABC):
    """Abstract base for all connectors."""
    
    def __init__(self, account_id: str, api_key: str, api_secret: str, sandbox: bool = False):
        self.account_id = account_id
        self.api_key = api_key
        self.api_secret = api_secret
        self.sandbox = sandbox
        self.is_connected = False
    
    @abstractmethod
    async def connect(self) -> bool:
        pass
    
    @abstractmethod
    async def get_balance(self) -> Dict[str, float]:
        pass
    
    @abstractmethod
    async def get_ohlcv(self, symbol: str, timeframe: str, limit: int = 100) -> List[List]:
        pass
    
    @abstractmethod
    async def place_order(self, symbol: str, side: str, order_type: str, 
                         amount: float, price: Optional[float] = None) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def get_positions(self) -> List[Dict[str, Any]]:
        pass
    
    @abstractmethod
    async def close_position(self, symbol: str, side: str) -> Dict[str, Any]:
        pass
```

### Phase 2: Refactor ExchangeConnector → CCXTConnector

**Old File**: `src/exchange/connector.py`
**New File**: `src/connectors/ccxt_connector.py`

Changes:
1. Rename `ExchangeConnector` → `CCXTConnector`
2. Inherit from `BaseConnector`
3. Add `account_id` parameter

```python
from src.connectors.base_connector import BaseConnector

class CCXTConnector(BaseConnector):
    """CCXT wrapper for crypto exchanges."""
    
    def __init__(self, account_id: str, exchange_name: str, api_key: str, 
                 api_secret: str, sandbox: bool = True):
        super().__init__(account_id, api_key, api_secret, sandbox)
        # ... rest of existing code
    
    # All existing methods stay the same:
    # - connect()
    # - get_ohlcv()
    # - place_market_order()
    # - place_limit_order()
    # etc.
```

### Phase 3: Create FXpro Connector

**New File**: `src/connectors/fxpro_connector.py`

```python
from src.connectors.base_connector import BaseConnector

class FXproConnector(BaseConnector):
    """FXpro connector for forex, stocks, commodities."""
    # ... (see FXPRO_INTEGRATION.md)
```

### Phase 4: Create Account Manager

**New File**: `src/accounts/account_manager.py`

Manages multiple accounts (replaces single account from .env):

```python
class AccountManager:
    def __init__(self):
        self.accounts: Dict[str, Account] = {}
        self.active_accounts: Dict[str, BaseConnector] = {}
    
    def register_account(self, account: Account) -> bool:
        # Create appropriate connector
        # Validate credentials
        pass
    
    async def activate_account(self, account_id: str) -> bool:
        # Connect to broker
        # Test connection
        pass
```

### Phase 5: Create Portfolio Manager

**New File**: `src/portfolio/portfolio_manager.py`

Aggregates across all accounts:

```python
class PortfolioManager:
    async def get_portfolio_balance(self) -> Dict:
        # Sum balance from all accounts
        pass
    
    async def get_portfolio_positions(self) -> Dict:
        # Collect positions from all accounts
        pass
    
    async def check_portfolio_health(self) -> Dict:
        # Check if portfolio exceeds drawdown limits
        pass
```

### Phase 6: Minimal Changes to TradingBot

**Current File**: `src/strategy/bot.py`

Keep almost everything the same. Just parametrize:

```python
# OLD: Hardcoded single account
def __init__(self, settings: Settings):
    self.settings = settings
    self.exchange = ExchangeConnector(settings)

# NEW: Accept any connector
def __init__(self, connector: BaseConnector, settings: Settings):
    self.settings = settings
    self.exchange = connector  # Can be CCXTConnector, FXproConnector, etc.
```

All the trading logic stays the same!

### Phase 7: New Multi-Account Bot

**New File**: `multi_account_bot.py`

```python
class MultiAccountBot:
    async def initialize(self):
        # Load config/accounts.yaml
        # Create AccountManager
        # Create PortfolioManager
        # For each account, create connector and TradingBot instance
    
    async def run_trading_cycle(self):
        # For each active account:
        #   For each symbol:
        #     Get TradingBot for that account
        #     Run analysis
        #     Execute trades
```

---

## Minimal Implementation Path

### Option A: Fastest (3 hours)
Start with **FXpro demo only**, keep Binance as backup:

```yaml
# config/accounts.yaml (minimal)
accounts:
  - id: "fxpro_demo"
    broker: "fxpro"
    api_key: ${FXPRO_API_KEY}
    api_secret: ${FXPRO_API_SECRET}
    symbols:
      - "EUR/USD"
      - "Gold"
      - "AAPL"
```

1. Create `FXproConnector` (copy template, modify for FXpro API)
2. Create `AccountManager` (basic version)
3. Create simple `multi_account_bot.py`
4. Test with EUR/USD
5. Add more symbols

### Option B: Complete (8 hours)
Add both FXpro AND Binance:

```yaml
accounts:
  - id: "fxpro_demo"
    broker: "fxpro"
    symbols: [EUR/USD, Gold, AAPL]
  
  - id: "binance_demo"
    broker: "binance"
    symbols: [BTC/USDT, ETH/USDT]
```

1. Refactor `ExchangeConnector` → `CCXTConnector`
2. Create `BaseConnector` interface
3. Create `FXproConnector`
4. Create `AccountManager` + `PortfolioManager`
5. Create `MultiAccountBot`
6. Test both accounts simultaneously

---

## File Changes Required

### Files to CREATE:

```
src/connectors/
├── __init__.py
├── base_connector.py           # NEW: Abstract interface
├── ccxt_connector.py           # NEW: CCXT wrapper (refactored from exchange/connector.py)
├── fxpro_connector.py          # NEW: FXpro API wrapper
└── connector_factory.py        # NEW: Factory to create right connector

src/accounts/
├── __init__.py
├── account_manager.py          # NEW: Manage multiple accounts
└── account_config.py           # NEW: Account data class

src/portfolio/
├── __init__.py
├── portfolio_manager.py        # NEW: Portfolio-level management
└── portfolio_stats.py          # NEW: Aggregate statistics

config/
├── accounts.example.yaml       # NEW: Multi-account config example
└── portfolio.example.yaml      # NEW: Portfolio settings

├── multi_account_bot.py        # NEW: Main multi-account entry point
├── MULTI_ACCOUNT_SETUP.md      # NEW: Comprehensive guide
└── FXPRO_INTEGRATION.md        # NEW: FXpro quick start
```

### Files to MODIFY:

```
src/exchange/
└── connector.py                # CHANGE: Rename class ExchangeConnector → CCXTConnector
                               # CHANGE: Inherit from BaseConnector
                               # CHANGE: Add account_id parameter

src/strategy/
└── bot.py                     # CHANGE: Accept BaseConnector parameter
                               # NO CHANGE: All trading logic stays the same

.env                           # CHANGE: Add FXPRO_* settings (optional)

requirements.txt               # CHANGE: Add fxpro API client (if available)
                               # or use aiohttp (already have)
```

### Files that DON'T CHANGE:

```
src/indicators/ichimoku.py     # ✅ Same - works for all assets
src/risk/management.py         # ✅ Same - portfolio-level limits added separately
src/utils/logger.py            # ✅ Same
src/utils/config.py            # ✅ Same - kept for single-account backward compatibility
dashboard.py                   # ✅ Same - just show more data
tests/                         # ✅ Same - create new tests for new classes
```

---

## Migration Strategy

### Week 1: Foundation
- [ ] Create `BaseConnector` interface
- [ ] Create `CCXTConnector` (refactored)
- [ ] Create `FXproConnector` (basic, with EUR/USD only)
- [ ] Test CCXT still works
- [ ] Test FXpro connection

### Week 2: Multi-Account
- [ ] Create `AccountManager`
- [ ] Create `PortfolioManager`
- [ ] Create `ConnectorFactory`
- [ ] Create `multi_account_bot.py` (basic)
- [ ] Test with 2 accounts

### Week 3: Expansion
- [ ] Add more FXpro symbols (Gold, stocks)
- [ ] Create `config/accounts.yaml`
- [ ] Create `config/portfolio.yaml`
- [ ] Test trading cycles
- [ ] Run live demo trading

### Week 4: Polish
- [ ] Update dashboard for multi-account
- [ ] Add portfolio statistics
- [ ] Optimize performance
- [ ] Add comprehensive tests
- [ ] Document for production

---

## Code Examples: Before & After

### Example 1: Initialize Bot

**BEFORE (Single Account)**
```python
from src.utils.config import load_config
from src.exchange.connector import ExchangeConnector
from src.strategy.bot import TradingBot

config = load_config()
exchange = ExchangeConnector(config)
bot = TradingBot(config)
await bot.analyze_signal()
```

**AFTER (Multi-Account)**
```python
from src.accounts.account_manager import AccountManager, Account
from src.connectors.connector_factory import create_connector
from src.portfolio.portfolio_manager import PortfolioManager
from src.strategy.bot import TradingBot

# Load config
config = load_yaml("config/accounts.yaml")

# Create managers
account_mgr = AccountManager()
for acc_config in config['accounts']:
    account = Account(**acc_config)
    account_mgr.register_account(account)
    await account_mgr.activate_account(account.id)

portfolio_mgr = PortfolioManager(account_mgr)

# Run for each account/symbol
for account_id in account_mgr.list_active_accounts():
    account = account_mgr.get_account(account_id)
    connector = account_mgr.active_accounts[account_id]
    
    for symbol in account.symbols:
        bot = TradingBot(connector, settings)
        analysis = await bot.analyze_signal()
```

### Example 2: Place Order

**BEFORE (Binance Only)**
```python
order = await exchange.place_market_order(
    symbol="BTC/USDT",
    side="buy",
    amount=0.1
)
```

**AFTER (Any Exchange/Asset)**
```python
# FXpro
connector_fxpro = account_mgr.active_accounts['fxpro_demo']
order = await connector_fxpro.place_market_order(
    symbol="EUR/USD",
    side="buy",
    amount=1.0  # 1 lot
)

# Binance
connector_binance = account_mgr.active_accounts['binance_demo']
order = await connector_binance.place_market_order(
    symbol="BTC/USDT",
    side="buy",
    amount=0.1  # 0.1 BTC
)

# Stock on FXpro
order = await connector_fxpro.place_market_order(
    symbol="AAPL",
    side="buy",
    amount=10  # 10 shares
)
```

### Example 3: Get Portfolio Stats

**BEFORE (Single Account)**
```python
balance = await exchange.get_balance()
positions = await exchange.get_open_orders("BTC/USDT")
```

**AFTER (Portfolio-Level)**
```python
# Get aggregated stats
stats = await portfolio_mgr.get_portfolio_stats()

print(f"Total Balance: ${stats['total_balance']}")
print(f"Active Accounts: {stats['accounts_active']}")
print(f"Total Positions: {stats['total_positions']}")

# Get per-account breakdown
for account_id, balance_info in stats['account_breakdown'].items():
    print(f"{account_id}: ${balance_info['total']}")

# Check portfolio health
health = await portfolio_mgr.check_portfolio_health()
if not health['is_healthy']:
    print(f"Alert: {health['alert']}")
```

---

## Testing Strategy

### Unit Tests

```python
# tests/test_connectors.py
async def test_fxpro_connector_connect():
    connector = FXproConnector("test", api_key, api_secret, sandbox=True)
    assert await connector.connect() == True
    assert connector.is_connected == True

async def test_fxpro_get_quote():
    connector = FXproConnector("test", api_key, api_secret, sandbox=True)
    await connector.connect()
    quote = await connector.get_quote("EUR/USD")
    assert quote['bid'] > 0
    assert quote['ask'] > quote['bid']

# tests/test_account_manager.py
async def test_account_manager_register():
    mgr = AccountManager()
    account = Account(
        id="test",
        broker="fxpro",
        api_key="test",
        api_secret="test",
        symbols=["EUR/USD"]
    )
    assert mgr.register_account(account) == True

# tests/test_portfolio_manager.py
async def test_portfolio_balance():
    mgr = PortfolioManager(account_manager)
    balance = await mgr.get_portfolio_balance()
    assert balance['total_balance'] > 0
    assert 'account_balances' in balance
```

### Integration Tests

```python
# tests/integration/test_multi_account.py
async def test_fxpro_and_binance():
    """Test trading with both FXpro and Binance."""
    bot = MultiAccountBot("config/accounts.yaml")
    await bot.initialize()
    
    stats = await bot.portfolio_manager.get_portfolio_stats()
    assert stats['accounts_active'] == 2
    assert stats['total_balance'] > 0

async def test_full_trading_cycle():
    """Test complete trading cycle across accounts."""
    bot = MultiAccountBot("config/accounts.yaml")
    await bot.initialize()
    await bot.run_trading_cycle()
    # Should complete without errors
```

---

## Rollback Plan

If something breaks, you can easily rollback:

```bash
# Old code still works
python main.py --mode paper

# New code is separate
python multi_account_bot.py

# If new code fails, switch back to old code
git checkout src/exchange/connector.py
python main.py
```

**Key principle**: We're adding NEW code, not breaking existing code.

---

## Performance Optimization

### Concurrent Account Analysis

Instead of processing accounts sequentially:

```python
# SLOW: Sequential
for account_id in account_manager.list_active_accounts():
    await analyze_account(account_id)  # Wait for each

# FAST: Concurrent (3x faster)
tasks = [
    analyze_account(account_id)
    for account_id in account_manager.list_active_accounts()
]
await asyncio.gather(*tasks)
```

### API Rate Limiting

Respect each exchange's rate limits:

```python
# FXpro: 100 requests/minute
# Binance: 1200 requests/minute

# Implement per-connector rate limiting
class BaseConnector:
    def __init__(self, account_id, ...):
        self.rate_limit_calls = []
        self.rate_limit_max_calls = 50  # Calls per minute
    
    def _check_rate_limit(self):
        # Enforce limit before each API call
```

---

## Summary

| Aspect | Single Account | Multi-Account |
|--------|---|---|
| Code Changes | ~5% refactoring | ~30% new code |
| Backward Compatible | Yes | Yes |
| Breaking Changes | None | None |
| Time to Implement | N/A | ~10-20 hours |
| Production Ready | Immediate | After testing |
| Risk | Very Low | Low |

**Next Steps**:
1. Create `BaseConnector` ← Start here
2. Create `FXproConnector`
3. Create `AccountManager`
4. Test with FXpro only
5. Expand to multiple accounts

