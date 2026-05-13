"""
Secure configuration loader with environment variable support.
Handles .env files and validates all required settings.
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from pydantic import BaseModel, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with validation."""

    # Exchange Configuration
    exchange_name: str = "binance"
    exchange_api_key: str = ""
    exchange_api_secret: str = ""
    exchange_sandbox: bool = True
    api_key: str = ""
    api_secret: str = ""
    api_passphrase: Optional[str] = None

    # Trading Parameters
    paper_trading: bool = True
    trading_pair: str = "BTC/USDT"
    timeframe: str = "15m"
    position_size_percent: float = 1.0
    max_daily_loss_percent: float = 5.0
    stop_loss_percent: float = 2.0
    take_profit_percent: float = 5.0

    # Ichimoku Parameters
    tenkan_period: int = 9
    kijun_period: int = 26
    senkou_span_b_period: int = 52
    chikou_period: int = 26

    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/trading_bot.log"

    # Sentiment Analysis
    enable_sentiment: bool = True
    sentiment_weight: float = 0.3

    # Risk Management
    max_positions: int = 3
    confirmation_candles: int = 2
    min_signal_strength: float = 60.0
    starting_balance: float = 10000.0

    # Alerts
    enable_alerts: bool = False
    alert_email: Optional[str] = None

    @field_validator("position_size_percent")
    @classmethod
    def validate_position_size(cls, v):
        if not 0 < v <= 100:
            raise ValueError("position_size_percent must be between 0 and 100")
        return v

    @field_validator("max_daily_loss_percent")
    @classmethod
    def validate_max_loss(cls, v):
        if not 0 < v <= 100:
            raise ValueError("max_daily_loss_percent must be between 0 and 100")
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Allow extra fields from .env


def load_config(env_path: Optional[str] = None) -> Settings:
    """
    Load configuration from environment variables and .env file.

    Args:
        env_path: Optional path to .env file. Defaults to current directory.

    Returns:
        Settings object with validated configuration.

    Raises:
        ValueError: If required settings are missing or invalid.
    """
    if env_path is None:
        env_path = Path(".env")
    else:
        env_path = Path(env_path)

    if env_path.exists():
        load_dotenv(env_path)

    # Validate that API credentials are set if not in sandbox/paper mode
    if not os.getenv("PAPER_TRADING", "true").lower() == "true":
        if not os.getenv("EXCHANGE_API_KEY") or not os.getenv(
            "EXCHANGE_API_SECRET"
        ):
            raise ValueError(
                "EXCHANGE_API_KEY and EXCHANGE_API_SECRET must be set for live trading"
            )

    settings = Settings()
    return settings


def get_config() -> Settings:
    """Get configuration instance (singleton pattern)."""
    if not hasattr(get_config, "_instance"):
        get_config._instance = load_config()
    return get_config._instance
