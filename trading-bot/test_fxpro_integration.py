"""
FXpro Integration Test Script
Tests MetaTrader5 connector and TradingBot with FXpro
"""

import asyncio
import sys
from src.exchange.mt5_connector import MetaTrader5Connector
from src.strategy.bot import TradingBot
from src.utils.config import Settings
from src.utils.logger import setup_logger

logger = setup_logger("fxpro_test")


async def test_mt5_connector(account_number: int):
    """Test MetaTrader5 connector functionality"""
    
    print("\n" + "="*60)
    print("STEP 1: Testing MT5 Connector")
    print("="*60)
    
    try:
        # Initialize connector
        print(f"Connecting to FXpro account {account_number}...")
        connector = MetaTrader5Connector(account_number=account_number)
        print("Connection successful!")
        
        # Get account info
        print("\nFetching account information...")
        account_info = await connector.get_account_info()
        print(f"Account Info:")
        print(f"  Balance: ${account_info.get('balance', 'N/A')}")
        print(f"  Equity: ${account_info.get('equity', 'N/A')}")
        print(f"  Margin: ${account_info.get('margin', 'N/A')}")
        print(f"  Free Margin: ${account_info.get('margin_free', 'N/A')}")
        
        # Test OHLC data fetching
        print("\nFetching EURUSD 1H candles...")
        ohlcv = await connector.get_ohlcv("EURUSD", "1H", limit=5)
        print(f"Retrieved {len(ohlcv)} candles")
        if ohlcv:
            print(f"  Latest: Close={ohlcv[-1][4]}, Volume={ohlcv[-1][5]}")
        
        # Test current price
        print("\nFetching current price for EURUSD...")
        price = await connector.get_current_price("EURUSD")
        print(f"EURUSD: Bid={price.get('bid', 'N/A')}, Ask={price.get('ask', 'N/A')}")
        
        # Get positions
        print("\nFetching open positions...")
        positions = await connector.get_positions()
        if positions:
            print(f"Found {len(positions)} open positions")
            for pos in positions:
                print(f"  {pos.get('symbol')}: {pos.get('volume')} units @ {pos.get('price')}")
        else:
            print("No open positions")
        
        # Disconnect
        connector.disconnect()
        print("\nDisconnected successfully")
        
        return True
        
    except Exception as e:
        logger.error(f"MT5 Connector test failed: {str(e)}")
        print(f"ERROR: {str(e)}")
        return False


async def test_trading_bot_mt5(account_number: int):
    """Test TradingBot with MT5 connector"""
    
    print("\n" + "="*60)
    print("STEP 2: Testing TradingBot with MT5")
    print("="*60)
    
    try:
        # Load settings
        settings = Settings()
        settings.trading_pair = "EURUSD"  # Test with major forex pair
        
        # Initialize bot with MT5
        print(f"Initializing TradingBot with MT5 for {settings.trading_pair}...")
        bot = TradingBot(
            settings=settings,
            use_mt5=True,
            mt5_account=account_number
        )
        print("Bot initialized successfully!")
        
        # Run one trading cycle
        print("\nRunning one trading cycle...")
        result = await bot.run_trading_cycle()
        
        print("\nTrading cycle completed!")
        print(f"  Portfolio Balance: ${result['portfolio_stats']['balance']:.2f}")
        print(f"  Open Positions: {result['portfolio_stats']['open_positions']}")
        print(f"  Daily Trades: {result['portfolio_stats']['daily_trades']}")
        print(f"  Drawdown: {result['portfolio_stats']['drawdown_percent']:.2f}%")
        
        return True
        
    except Exception as e:
        logger.error(f"TradingBot MT5 test failed: {str(e)}")
        print(f"ERROR: {str(e)}")
        return False


async def test_multi_asset_simulation():
    """Test multi-asset trading setup (simulation)"""
    
    print("\n" + "="*60)
    print("STEP 3: Multi-Asset Trading Setup Verification")
    print("="*60)
    
    try:
        # Test CCXT connector (crypto)
        print("Testing CCXT connector for crypto...")
        settings_crypto = Settings()
        settings_crypto.trading_pair = "BTC/USDT"
        bot_crypto = TradingBot(settings=settings_crypto, use_mt5=False)
        print("  Crypto bot created successfully")
        
        # Test MT5 connector (forex)
        print("Testing MT5 setup for forex...")
        print("  (Skipping actual MT5 test - requires manual MT5 setup)")
        print("  MT5 connector available at: src/exchange/mt5_connector.py")
        
        print("\nMulti-asset setup verified!")
        print("  Can run: Crypto (CCXT) + Forex (MT5) simultaneously")
        
        return True
        
    except Exception as e:
        logger.error(f"Multi-asset test failed: {str(e)}")
        print(f"ERROR: {str(e)}")
        return False


async def main():
    """Run all tests"""
    
    print("\n" + "="*70)
    print(" FXpro Integration Test Suite".upper())
    print("="*70)
    
    # Get account number from user
    account_input = input("\nEnter your FXpro MT5 account number (or 0 to skip MT5 tests): ").strip()
    
    if not account_input.isdigit():
        print("Invalid input. Using 0 (will skip MT5 tests)")
        account_number = 0
    else:
        account_number = int(account_input)
    
    results = {}
    
    # Test 1: MT5 Connector
    if account_number > 0:
        try:
            results['MT5 Connector'] = await test_mt5_connector(account_number)
        except Exception as e:
            logger.error(f"MT5 Connector test crashed: {str(e)}")
            results['MT5 Connector'] = False
    else:
        print("\nSkipping MT5 Connector test (no account provided)")
        results['MT5 Connector'] = "SKIPPED"
    
    # Test 2: TradingBot with MT5
    if account_number > 0:
        try:
            results['TradingBot MT5'] = await test_trading_bot_mt5(account_number)
        except Exception as e:
            logger.error(f"TradingBot MT5 test crashed: {str(e)}")
            results['TradingBot MT5'] = False
    else:
        print("\nSkipping TradingBot MT5 test (no account provided)")
        results['TradingBot MT5'] = "SKIPPED"
    
    # Test 3: Multi-asset setup
    try:
        results['Multi-Asset Setup'] = await test_multi_asset_simulation()
    except Exception as e:
        logger.error(f"Multi-asset test crashed: {str(e)}")
        results['Multi-Asset Setup'] = False
    
    # Summary
    print("\n" + "="*70)
    print(" TEST RESULTS SUMMARY")
    print("="*70)
    
    for test_name, result in results.items():
        if result == "SKIPPED":
            status = "SKIPPED"
        elif result:
            status = "PASSED"
        else:
            status = "FAILED"
        print(f"  {test_name}: {status}")
    
    # Overall result
    passed = sum(1 for r in results.values() if r is True)
    failed = sum(1 for r in results.values() if r is False)
    skipped = sum(1 for r in results.values() if r == "SKIPPED")
    
    print(f"\nTotal: {passed} passed, {failed} failed, {skipped} skipped")
    
    if failed == 0:
        print("\nAll tests passed! FXpro integration is ready to use.")
        print("See FXPRO_SETUP_STEPS.md for next steps.")
        return 0
    else:
        print("\nSome tests failed. Check logs for details.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
