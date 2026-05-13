"""
Configuration examples for different exchanges and scenarios.
Copy and modify the relevant section for your use case.
"""

# ============================================================================
# EXAMPLE 1: Binance Paper Trading (Recommended for beginners)
# ============================================================================
# .env content:
"""
EXCHANGE_NAME=binance
EXCHANGE_API_KEY=
EXCHANGE_API_SECRET=
EXCHANGE_SANDBOX=true

PAPER_TRADING=true
TRADING_PAIR=BTC/USDT
TIMEFRAME=15m
POSITION_SIZE_PERCENT=1.0
MAX_DAILY_LOSS_PERCENT=5.0

TENKAN_PERIOD=9
KIJUN_PERIOD=26
SENKOU_SPAN_B_PERIOD=52
CHIKOU_PERIOD=26

LOG_LEVEL=INFO
LOG_FILE=logs/trading_bot.log
"""

# ============================================================================
# EXAMPLE 2: Kraken Live Trading (Conservative)
# ============================================================================
# .env content:
"""
EXCHANGE_NAME=kraken
EXCHANGE_API_KEY=your_actual_api_key
EXCHANGE_API_SECRET=your_actual_api_secret
EXCHANGE_SANDBOX=false

PAPER_TRADING=false
TRADING_PAIR=BTC/USD
TIMEFRAME=1h
POSITION_SIZE_PERCENT=0.5
MAX_DAILY_LOSS_PERCENT=2.0

TENKAN_PERIOD=9
KIJUN_PERIOD=26
SENKOU_SPAN_B_PERIOD=52
CHIKOU_PERIOD=26

LOG_LEVEL=INFO
LOG_FILE=logs/trading_bot.log
"""

# ============================================================================
# EXAMPLE 3: Luno SA Local Trading (Paper Mode)
# ============================================================================
# .env content:
"""
EXCHANGE_NAME=luno
EXCHANGE_API_KEY=
EXCHANGE_API_SECRET=
EXCHANGE_SANDBOX=false

PAPER_TRADING=true
TRADING_PAIR=BTC/ZAR
TIMEFRAME=1h
POSITION_SIZE_PERCENT=2.0
MAX_DAILY_LOSS_PERCENT=5.0

TENKAN_PERIOD=9
KIJUN_PERIOD=26
SENKOU_SPAN_B_PERIOD=52
CHIKOU_PERIOD=26

LOG_LEVEL=DEBUG
LOG_FILE=logs/trading_bot.log
"""

# ============================================================================
# EXAMPLE 4: Multiple Timeframes Strategy
# ============================================================================
# For 15m scalping:
"""
TRADING_PAIR=BTC/USDT
TIMEFRAME=15m
POSITION_SIZE_PERCENT=1.0
"""

# For 1h swing trading:
"""
TRADING_PAIR=BTC/USDT
TIMEFRAME=1h
POSITION_SIZE_PERCENT=2.0
"""

# For 4h position trading:
"""
TRADING_PAIR=BTC/USDT
TIMEFRAME=4h
POSITION_SIZE_PERCENT=3.0
"""

# For daily strategy:
"""
TRADING_PAIR=BTC/USDT
TIMEFRAME=1d
POSITION_SIZE_PERCENT=5.0
"""

# ============================================================================
# EXAMPLE 5: Altcoin Trading
# ============================================================================
# Ethereum:
"""
TRADING_PAIR=ETH/USDT
TIMEFRAME=1h
POSITION_SIZE_PERCENT=1.5
"""

# Small-cap (Higher Risk):
"""
TRADING_PAIR=ALTCOIN/USDT
TIMEFRAME=4h
POSITION_SIZE_PERCENT=0.5
MAX_DAILY_LOSS_PERCENT=3.0
"""

# ============================================================================
# EXCHANGE SETUP GUIDE
# ============================================================================

# BINANCE (Global, Most Liquid)
# 1. Go to https://www.binance.com/en/register
# 2. Create account and verify identity
# 3. Go to API Management (https://www.binance.com/en/usersupport/faq/360002502072)
# 4. Create new API key:
#    - Enable "Read" for fetching data
#    - Enable "Spot Trading" for trading
#    - Enable "Read" for account data
#    - DISABLE "Withdraw" for security
# 5. Copy API Key and Secret to .env
# 6. Set IP whitelist to your home IP

# KRAKEN (Reliable, Pro-friendly)
# 1. Go to https://www.kraken.com
# 2. Create account and verify
# 3. Go to Settings → API (https://www.kraken.com/u/settings/api)
# 4. Generate API key:
#    - Choose "Starter" tier for basic trading
#    - Allow "Query Funds, Query Open Orders, Query Closed Orders, Query Trades"
#    - Allow "Access Funding Deposit Addresses, Get Deposit Methods, Get Deposit Status"
#    - Disable fund operations for safety
# 5. Copy to .env

# LUNO (South Africa Native)
# 1. Go to https://www.luno.com
# 2. Create account (supports ZA ID)
# 3. Settings → API Keys
# 4. Create new key with appropriate permissions
# 5. Copy to .env

# VALR (Crypto-native SA Exchange)
# 1. Go to https://www.valr.com
# 2. Register and verify
# 3. Settings → API Keys
# 4. Create read/write key
# 5. Copy to .env

# BYBIT (Derivatives Focused)
# 1. Go to https://www.bybit.com
# 2. Create account (may need VPN from SA)
# 3. Account → API Management
# 4. Create API key with "Account" and "Spot Trading" permissions
# 5. Copy to .env

# ============================================================================
# GETTING TEST API KEYS (PAPER TRADING)
# ============================================================================

# Binance Testnet:
# 1. Go to https://testnet.binance.vision
# 2. Use same account credentials
# 3. Get testnet API key
# 4. Use: EXCHANGE_SANDBOX=true

# Kraken Sandbox:
# 1. Kraken doesn't have official sandbox
# 2. Use: PAPER_TRADING=true in .env
# 3. Bot will simulate trades

# ============================================================================
# SECURITY CHECKLIST
# ============================================================================

# Before going live, verify:
# ☐ API key has ONLY necessary permissions
# ☐ IP whitelist is set on exchange
# ☐ Withdrawal permissions are DISABLED
# ☐ .env file is in .gitignore
# ☐ No credentials in any code files
# ☐ Paper trading works for 2+ weeks
# ☐ Emergency stop procedures tested
# ☐ Logs don't contain sensitive data
# ☐ Backup of configuration exists
# ☐ Daily monitoring plan in place

# ============================================================================
# POSITION SIZING GUIDE
# ============================================================================

# Conservative (Low Risk - Recommended for beginners):
POSITION_SIZE_PERCENT=0.5    # Risk 0.5% per trade
MAX_DAILY_LOSS_PERCENT=2.0   # Stop after 2% loss

# Moderate (Balanced):
POSITION_SIZE_PERCENT=1.0    # Risk 1% per trade
MAX_DAILY_LOSS_PERCENT=5.0   # Stop after 5% loss

# Aggressive (High Risk):
POSITION_SIZE_PERCENT=2.0    # Risk 2% per trade
MAX_DAILY_LOSS_PERCENT=10.0  # Stop after 10% loss

# Very Aggressive (Risky - Not recommended):
POSITION_SIZE_PERCENT=5.0    # Risk 5% per trade
MAX_DAILY_LOSS_PERCENT=20.0  # Stop after 20% loss

# ============================================================================
# ICHIMOKU PARAMETERS EXPLAINED
# ============================================================================

# TENKAN_PERIOD=9
# - Conversion line using 9 periods
# - Faster, more sensitive to price changes
# - Good for scalping (15m, 1h)

# KIJUN_PERIOD=26
# - Base line using 26 periods (~1 day for 1h candles)
# - Medium-term trend indicator
# - When Tenkan > Kijun: bullish

# SENKOU_SPAN_B_PERIOD=52
# - Longer-term (2 days for 1h candles)
# - Forms the cloud with Senkou A
# - Price above cloud = bullish bias

# CHIKOU_PERIOD=26
# - Lagging span for confirmation
# - Chikou above price = bullish confirmation
# - Plotted 26 periods behind

# Standard parameters (RECOMMENDED):
# TENKAN_PERIOD=9
# KIJUN_PERIOD=26
# SENKOU_SPAN_B_PERIOD=52
# CHIKOU_PERIOD=26

# Faster (More signals, more false alarms):
# TENKAN_PERIOD=5
# KIJUN_PERIOD=13
# SENKOU_SPAN_B_PERIOD=26
# CHIKOU_PERIOD=13

# Slower (Fewer signals, more confirmation):
# TENKAN_PERIOD=13
# KIJUN_PERIOD=39
# SENKOU_SPAN_B_PERIOD=78
# CHIKOU_PERIOD=39

# ============================================================================
# LOGGING LEVELS EXPLAINED
# ============================================================================

# DEBUG: Everything (very verbose, use for troubleshooting)
LOG_LEVEL=DEBUG

# INFO: Normal operation (recommended for live trading)
LOG_LEVEL=INFO

# WARNING: Only warnings and errors (minimal logging)
LOG_LEVEL=WARNING

# ERROR: Only errors (emergency logging)
LOG_LEVEL=ERROR

# ============================================================================
# SA TAX CONSIDERATIONS
# ============================================================================

# Important for South African traders:
# 1. Keep detailed trade records (SARS may audit)
# 2. Report capital gains tax on profits
# 3. Document start and end dates
# 4. Save CSV export of all trades
# 5. Consult tax advisor on:
#    - Crypto gains tax treatment
#    - FAIS Act compliance
#    - Reporting requirements
#
# Files to keep for tax purposes:
# - logs/trading_bot.log (all trades)
# - .env history (record of parameters)
# - Exchange transaction history
# - Bank deposits/withdrawals records

# ============================================================================
# TROUBLESHOOTING CONFIGURATIONS
# ============================================================================

# If getting rate limited:
# - Reduce analysis frequency
# - Use longer timeframes (4h instead of 15m)
# - Add delay between cycles

# If getting connection timeouts:
# - Check internet connection
# - Try different exchange
# - Enable VPN for geo-blocked exchanges

# If signals are missing:
# - Check market has enough history
# - Verify trading pair exists
# - Check timeframe setting
# - Review logs for errors

# If large drawdown:
# - Review signal accuracy
# - Check stop-loss settings
# - Reduce position size
# - Switch to paper mode

# ============================================================================
# RECOMMENDED STARTING CONFIG
# ============================================================================

# For South Africa + Crypto + Beginner:
"""
EXCHANGE_NAME=luno
EXCHANGE_API_KEY=
EXCHANGE_API_SECRET=
EXCHANGE_SANDBOX=false

PAPER_TRADING=true
TRADING_PAIR=BTC/ZAR
TIMEFRAME=1h
POSITION_SIZE_PERCENT=1.0
MAX_DAILY_LOSS_PERCENT=5.0

TENKAN_PERIOD=9
KIJUN_PERIOD=26
SENKOU_SPAN_B_PERIOD=52
CHIKOU_PERIOD=26

LOG_LEVEL=INFO
LOG_FILE=logs/trading_bot.log

ENABLE_ALERTS=false
"""

# Run this for 2-4 weeks in paper mode, then gradually transition to live with 
# small real positions (1% of capital).
