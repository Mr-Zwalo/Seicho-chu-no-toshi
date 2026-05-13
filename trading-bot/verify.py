#!/usr/bin/env python3
"""
Ichimoku Trading Bot - Implementation Verification Script
Run this to verify all components are working correctly.
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Verify Python 3.9+ is installed."""
    print("✓ Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"  ✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ❌ Python {version.major}.{version.minor} detected (need 3.9+)")
        return False


def check_project_structure():
    """Verify project structure is complete."""
    print("\n✓ Checking project structure...")
    
    required_files = [
        "main.py",
        "requirements.txt",
        ".env.example",
        ".gitignore",
        "README.md",
        "QUICKSTART.md",
        "PROJECT_STATUS.md",
        "CONFIG_EXAMPLES.md",
        "setup.ps1",
    ]
    
    required_dirs = [
        "src",
        "src/exchange",
        "src/indicators",
        "src/risk",
        "src/utils",
        "src/strategy",
        "src/paper",
        "tests",
        "config",
        "logs",
    ]
    
    required_modules = [
        "src/__init__.py",
        "src/exchange/__init__.py",
        "src/exchange/connector.py",
        "src/indicators/__init__.py",
        "src/indicators/ichimoku.py",
        "src/risk/__init__.py",
        "src/risk/management.py",
        "src/utils/__init__.py",
        "src/utils/config.py",
        "src/utils/logger.py",
        "src/utils/encryption.py",
        "src/strategy/__init__.py",
        "src/paper/__init__.py",
        "tests/__init__.py",
        "tests/test_ichimoku.py",
        "tests/test_risk_management.py",
    ]
    
    all_good = True
    
    # Check files
    for filename in required_files:
        if Path(filename).exists():
            print(f"  ✅ {filename}")
        else:
            print(f"  ❌ {filename} NOT FOUND")
            all_good = False
    
    # Check directories
    for dirname in required_dirs:
        if Path(dirname).exists():
            print(f"  ✅ {dirname}/")
        else:
            print(f"  ❌ {dirname}/ NOT FOUND")
            all_good = False
    
    # Check modules
    for module in required_modules:
        if Path(module).exists():
            print(f"  ✅ {module}")
        else:
            print(f"  ❌ {module} NOT FOUND")
            all_good = False
    
    return all_good


def check_configuration():
    """Verify configuration setup."""
    print("\n✓ Checking configuration...")
    
    if Path(".env").exists():
        print("  ✅ .env file exists")
        # Check for credentials
        with open(".env") as f:
            content = f.read()
            if "your_" in content or "" == content.split("=")[1]:
                print("  ⚠️  .env needs to be configured with your API credentials")
                return False
            else:
                print("  ✅ .env appears to be configured")
        return True
    else:
        print("  ⚠️  .env not found (copy from .env.example)")
        return False


def check_dependencies():
    """Check if key dependencies are available."""
    print("\n✓ Checking dependencies...")
    
    dependencies = [
        "ccxt",
        "pandas",
        "numpy",
        "pydantic",
        "colorlog",
        "cryptography",
    ]
    
    all_found = True
    for package in dependencies:
        try:
            __import__(package.replace("-", "_"))
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} NOT INSTALLED")
            all_found = False
    
    if not all_found:
        print("\n  💡 Run: pip install -r requirements.txt")
    
    return all_found


def verify_ichimoku():
    """Quick verification of Ichimoku calculations."""
    print("\n✓ Verifying Ichimoku indicator...")
    
    try:
        import pandas as pd
        import numpy as np
        from src.indicators.ichimoku import IchimokuIndicator
        
        # Create test data
        np.random.seed(42)
        dates = pd.date_range(start="2024-01-01", periods=100, freq="15min")
        closes = 45000 + np.cumsum(np.random.randn(100) * 100)
        
        df = pd.DataFrame({
            "timestamp": dates,
            "Open": closes + np.random.randn(100) * 50,
            "High": closes + abs(np.random.randn(100) * 50),
            "Low": closes - abs(np.random.randn(100) * 50),
            "Close": closes,
            "Volume": np.random.uniform(10, 100, 100),
        })
        
        # Calculate Ichimoku
        ichimoku = IchimokuIndicator()
        df_ichimoku = ichimoku.calculate(df)
        
        # Check all components exist
        components = ["tenkan_sen", "kijun_sen", "senkou_a", "senkou_b", "chikou_span"]
        for component in components:
            if component in df_ichimoku.columns:
                print(f"  ✅ {component} calculated")
            else:
                print(f"  ❌ {component} NOT found")
                return False
        
        # Generate signal
        signal = IchimokuIndicator.generate_signal(df_ichimoku)
        
        valid_signals = ["STRONG_BUY", "BUY", "NEUTRAL", "SELL", "STRONG_SELL"]
        if signal["signal"] in valid_signals:
            print(f"  ✅ Signal generation: {signal['signal']} ({signal['strength']:.0f}%)")
        else:
            print(f"  ❌ Invalid signal: {signal['signal']}")
            return False
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error verifying Ichimoku: {str(e)}")
        return False


def verify_risk_management():
    """Quick verification of risk management."""
    print("\n✓ Verifying risk management...")
    
    try:
        from src.risk.management import RiskManager, Position
        from datetime import datetime
        
        # Create risk manager
        rm = RiskManager(account_balance=10000)
        
        # Test position sizing
        size = rm.calculate_position_size(
            symbol="BTC/USDT",
            entry_price=45000,
            stop_loss=44000,
        )
        
        if size > 0:
            print(f"  ✅ Position sizing: {size:.8f} BTC")
        else:
            print(f"  ❌ Position sizing failed")
            return False
        
        # Test stop loss calculation
        sl, tp = rm.calculate_stop_loss_take_profit(45000, "buy")
        
        if sl < 45000 < tp:
            print(f"  ✅ Stop loss: {sl:.2f}, Take profit: {tp:.2f}")
        else:
            print(f"  ❌ Stop loss/TP calculation failed")
            return False
        
        # Test position management
        position = Position(
            symbol="BTC/USDT",
            entry_price=45000,
            amount=0.1,
            side="buy",
            entry_time=datetime.now().isoformat(),
            stop_loss=sl,
            take_profit=tp,
        )
        
        added = rm.add_position(position)
        if added:
            print(f"  ✅ Position management working")
        else:
            print(f"  ❌ Position management failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error verifying risk management: {str(e)}")
        return False


def verify_exchange_connector():
    """Quick verification of exchange connector."""
    print("\n✓ Verifying exchange connector...")
    
    try:
        from src.utils.config import load_config
        from src.exchange.connector import ExchangeConnector
        
        # Load config
        config = load_config(".env")
        
        # Create connector
        connector = ExchangeConnector(config)
        
        print(f"  ✅ Exchange: {config.exchange_name}")
        print(f"  ✅ Paper trading: {config.paper_trading}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error verifying connector: {str(e)}")
        return False


def main():
    """Run all verification checks."""
    print("""
╔════════════════════════════════════════════════════════════════╗
║     ICHIMOKU TRADING BOT - IMPLEMENTATION VERIFICATION        ║
╚════════════════════════════════════════════════════════════════╝
    """)
    
    checks = [
        ("Python Version", check_python_version),
        ("Project Structure", check_project_structure),
        ("Configuration", check_configuration),
        ("Dependencies", check_dependencies),
        ("Ichimoku Indicator", verify_ichimoku),
        ("Risk Management", verify_risk_management),
        ("Exchange Connector", verify_exchange_connector),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name}: {str(e)}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {name}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All checks passed! Bot is ready to use.")
        print("\nNext step: python main.py --paper")
        return 0
    else:
        print(f"\n⚠️  {total - passed} check(s) failed. See above for details.")
        print("\nCommon fixes:")
        print("  1. Run: pip install -r requirements.txt")
        print("  2. Copy .env.example to .env")
        print("  3. Configure .env with your API credentials")
        return 1


if __name__ == "__main__":
    sys.exit(main())
