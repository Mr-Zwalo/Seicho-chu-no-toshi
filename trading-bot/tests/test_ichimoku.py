"""
Unit tests for Ichimoku indicator implementation.
Tests calculation accuracy and signal generation.
"""

import pytest
import pandas as pd
import numpy as np
from src.indicators.ichimoku import IchimokuIndicator


@pytest.fixture
def sample_ohlcv_data():
    """Generate sample OHLCV data for testing."""
    dates = pd.date_range(start="2024-01-01", periods=100, freq="15min")
    np.random.seed(42)

    # Generate realistic OHLCV data
    base_price = 45000
    closes = base_price + np.cumsum(np.random.randn(100) * 100)
    highs = closes + np.abs(np.random.randn(100) * 50)
    lows = closes - np.abs(np.random.randn(100) * 50)
    opens = closes + np.random.randn(100) * 50
    volumes = np.random.uniform(10, 100, 100)

    df = pd.DataFrame({
        "timestamp": dates,
        "Open": opens,
        "High": highs,
        "Low": lows,
        "Close": closes,
        "Volume": volumes,
    })

    return df


def test_ichimoku_initialization():
    """Test Ichimoku indicator initialization."""
    ichimoku = IchimokuIndicator()

    assert ichimoku.tenkan_period == 9
    assert ichimoku.kijun_period == 26
    assert ichimoku.senkou_b_period == 52
    assert ichimoku.chikou_period == 26


def test_ichimoku_calculation(sample_ohlcv_data):
    """Test Ichimoku component calculations."""
    ichimoku = IchimokuIndicator()
    df = ichimoku.calculate(sample_ohlcv_data)

    # Check that all components are calculated
    assert "tenkan_sen" in df.columns
    assert "kijun_sen" in df.columns
    assert "senkou_a" in df.columns
    assert "senkou_b" in df.columns
    assert "chikou_span" in df.columns
    assert "cloud_top" in df.columns
    assert "cloud_bottom" in df.columns

    # Check values are not all NaN after initial period
    assert df["tenkan_sen"].notna().sum() > 50
    assert df["kijun_sen"].notna().sum() > 50


def test_signal_generation(sample_ohlcv_data):
    """Test signal generation logic."""
    ichimoku = IchimokuIndicator()
    df = ichimoku.calculate(sample_ohlcv_data)

    signal = IchimokuIndicator.generate_signal(df)

    # Check signal structure
    assert "signal" in signal
    assert "strength" in signal
    assert "points" in signal
    assert "reasons" in signal

    # Check signal is valid
    valid_signals = ["STRONG_BUY", "BUY", "NEUTRAL", "SELL", "STRONG_SELL"]
    assert signal["signal"] in valid_signals

    # Check strength is 0-100
    assert 0 <= signal["strength"] <= 100


def test_support_resistance(sample_ohlcv_data):
    """Test support and resistance level calculation."""
    ichimoku = IchimokuIndicator()
    df = ichimoku.calculate(sample_ohlcv_data)

    support, resistance = IchimokuIndicator.get_support_resistance(df)

    # Support should be less than resistance
    assert support < resistance
    assert support > 0
    assert resistance > 0


def test_insufficient_data():
    """Test behavior with insufficient data."""
    ichimoku = IchimokuIndicator()

    # Create minimal DataFrame
    df = pd.DataFrame({
        "Open": [100],
        "High": [101],
        "Low": [99],
        "Close": [100],
        "Volume": [10],
    })

    signal = IchimokuIndicator.generate_signal(df)

    assert signal["signal"] == "NEUTRAL"
    assert signal["strength"] == 0
    assert "Insufficient data" in signal["reason"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
