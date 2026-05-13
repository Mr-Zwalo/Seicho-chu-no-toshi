"""
Ichimoku Cloud indicator implementation.
One of the most comprehensive technical indicators for trend identification and support/resistance.

Components:
- Tenkan-sen (Conversion Line): 9-period high/low average
- Kijun-sen (Base Line): 26-period high/low average
- Senkou Span A (Leading Span A): Average of Tenkan and Kijun, plotted 26 periods ahead
- Senkou Span B (Leading Span B): 52-period high/low average, plotted 26 periods ahead
- Chikou Span (Lagging Span): Close plotted 26 periods behind
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, Optional
from src.utils.logger import setup_logger

logger = setup_logger("ichimoku_indicator")


class IchimokuIndicator:
    """Calculate and manage Ichimoku Cloud indicator."""

    def __init__(
        self,
        tenkan_period: int = 9,
        kijun_period: int = 26,
        senkou_b_period: int = 52,
        chikou_period: int = 26,
    ):
        """
        Initialize Ichimoku calculator.

        Args:
            tenkan_period: Tenkan-sen period (default: 9)
            kijun_period: Kijun-sen period (default: 26)
            senkou_b_period: Senkou Span B period (default: 52)
            chikou_period: Chikou Span period (default: 26)
        """
        self.tenkan_period = tenkan_period
        self.kijun_period = kijun_period
        self.senkou_b_period = senkou_b_period
        self.chikou_period = chikou_period

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate all Ichimoku components.

        Args:
            df: DataFrame with OHLCV data (Open, High, Low, Close columns required)

        Returns:
            DataFrame with added Ichimoku columns
        """
        df = df.copy()

        # Calculate Tenkan-sen (9-period high/low average)
        df["tenkan_high"] = df["High"].rolling(window=self.tenkan_period).max()
        df["tenkan_low"] = df["Low"].rolling(window=self.tenkan_period).min()
        df["tenkan_sen"] = (df["tenkan_high"] + df["tenkan_low"]) / 2

        # Calculate Kijun-sen (26-period high/low average)
        df["kijun_high"] = df["High"].rolling(window=self.kijun_period).max()
        df["kijun_low"] = df["Low"].rolling(window=self.kijun_period).min()
        df["kijun_sen"] = (df["kijun_high"] + df["kijun_low"]) / 2

        # Calculate Senkou Span A (average of Tenkan and Kijun, 26 periods ahead)
        df["senkou_a"] = ((df["tenkan_sen"] + df["kijun_sen"]) / 2).shift(
            self.chikou_period
        )

        # Calculate Senkou Span B (52-period high/low, 26 periods ahead)
        df["senkou_b_high"] = df["High"].rolling(window=self.senkou_b_period).max()
        df["senkou_b_low"] = df["Low"].rolling(window=self.senkou_b_period).min()
        df["senkou_b"] = ((df["senkou_b_high"] + df["senkou_b_low"]) / 2).shift(
            self.chikou_period
        )

        # Calculate Chikou Span (close 26 periods behind / current price)
        df["chikou_span"] = df["Close"].shift(-self.chikou_period)

        # Cloud (Kumo): Region between Senkou A and B
        df["cloud_top"] = df[["senkou_a", "senkou_b"]].max(axis=1)
        df["cloud_bottom"] = df[["senkou_a", "senkou_b"]].min(axis=1)

        return df

    @staticmethod
    def generate_signal(df: pd.DataFrame) -> Dict[str, any]:
        """
        Generate trading signals based on Ichimoku.

        Signal Logic:
        - BULLISH: Price above cloud, Tenkan > Kijun, Chikou above price
        - BEARISH: Price below cloud, Tenkan < Kijun, Chikou below price
        - NEUTRAL: Price in cloud or mixed signals

        Args:
            df: DataFrame with Ichimoku components

        Returns:
            Dictionary with signal information
        """
        if len(df) < 2:
            return {
                "signal": "NEUTRAL",
                "strength": 0,
                "reason": "Insufficient data",
            }

        current = df.iloc[-1]
        previous = df.iloc[-2]

        signal_points = 0
        reasons = []

        # Price position relative to cloud
        if current["Close"] > current["cloud_top"]:
            signal_points += 2
            reasons.append("Price above cloud (bullish)")
        elif current["Close"] < current["cloud_bottom"]:
            signal_points -= 2
            reasons.append("Price below cloud (bearish)")
        else:
            reasons.append("Price in cloud (neutral)")

        # Tenkan-sen vs Kijun-sen (TK Cross)
        if current["tenkan_sen"] > current["kijun_sen"]:
            signal_points += 1
            if previous["tenkan_sen"] <= previous["kijun_sen"]:
                signal_points += 1
                reasons.append("Bullish TK crossover")
            else:
                reasons.append("Tenkan above Kijun (bullish)")
        elif current["tenkan_sen"] < current["kijun_sen"]:
            signal_points -= 1
            if previous["tenkan_sen"] >= previous["kijun_sen"]:
                signal_points -= 1
                reasons.append("Bearish TK crossover")
            else:
                reasons.append("Tenkan below Kijun (bearish)")

        # Chikou Span (behind current price)
        if current["chikou_span"] > current["Close"]:
            signal_points += 1
            reasons.append("Chikou above price (bullish)")
        elif current["chikou_span"] < current["Close"]:
            signal_points -= 1
            reasons.append("Chikou below price (bearish)")

        # Determine final signal
        if signal_points >= 3:
            signal = "STRONG_BUY"
        elif signal_points >= 1:
            signal = "BUY"
        elif signal_points <= -3:
            signal = "STRONG_SELL"
        elif signal_points <= -1:
            signal = "SELL"
        else:
            signal = "NEUTRAL"

        # Calculate signal strength (0-100)
        strength = min(100, abs(signal_points) * 25)

        return {
            "signal": signal,
            "strength": strength,
            "points": signal_points,
            "reasons": reasons,
            "tenkan": float(current["tenkan_sen"]),
            "kijun": float(current["kijun_sen"]),
            "senkou_a": float(current["senkou_a"]),
            "senkou_b": float(current["senkou_b"]),
            "chikou": float(current["chikou_span"]),
            "price": float(current["Close"]),
            "cloud_top": float(current["cloud_top"]),
            "cloud_bottom": float(current["cloud_bottom"]),
        }

    @staticmethod
    def get_support_resistance(df: pd.DataFrame) -> Tuple[float, float]:
        """
        Get support and resistance levels from Ichimoku.

        Args:
            df: DataFrame with Ichimoku components

        Returns:
            Tuple of (support, resistance) levels
        """
        current = df.iloc[-1]

        # Support: Cloud bottom or Kijun-sen
        support = min(current["cloud_bottom"], current["kijun_sen"])

        # Resistance: Cloud top or Tenkan-sen
        resistance = max(current["cloud_top"], current["tenkan_sen"])

        return support, resistance
