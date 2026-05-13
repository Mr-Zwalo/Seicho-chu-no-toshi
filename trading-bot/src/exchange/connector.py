"""
Secure exchange connector wrapper using CCXT.
Handles API connections with rate limiting, error handling, and security measures.
"""

import ccxt
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from src.utils.logger import setup_logger
from src.utils.config import Settings

logger = setup_logger("exchange_connector")


class ExchangeConnector:
    """
    Secure wrapper around CCXT for exchange interactions.
    Implements rate limiting, error handling, and retry logic.
    """

    def __init__(self, settings: Settings):
        """
        Initialize exchange connector.

        Args:
            settings: Configuration settings

        Raises:
            ValueError: If exchange is not supported
        """
        self.settings = settings
        self.exchange_name = settings.exchange_name.lower()
        self.paper_trading = settings.paper_trading

        # Validate exchange
        if self.exchange_name not in ccxt.exchanges:
            raise ValueError(
                f"Exchange '{self.exchange_name}' not supported. "
                f"Available: {', '.join(ccxt.exchanges[:10])}..."
            )

        # Initialize exchange
        exchange_class = getattr(ccxt, self.exchange_name)
        self.exchange = exchange_class(
            {
                "apiKey": settings.exchange_api_key if not settings.paper_trading else "",
                "secret": settings.exchange_api_secret if not settings.paper_trading else "",
                "enableRateLimit": True,
                "sandbox": settings.exchange_sandbox,
            }
        )

        # Rate limiting
        self.rate_limit_calls = []
        self.rate_limit_max_calls = 10  # Calls per minute
        self.rate_limit_period = 60  # Seconds

        logger.info(
            f"Exchange connector initialized: {self.exchange_name} "
            f"(sandbox={settings.exchange_sandbox}, paper_trading={settings.paper_trading})"
        )

    def _check_rate_limit(self) -> None:
        """
        Check and enforce rate limiting.
        Raises warning if approaching limits.
        """
        now = datetime.now()
        cutoff = now - timedelta(seconds=self.rate_limit_period)

        # Remove old calls outside the window
        self.rate_limit_calls = [
            call_time for call_time in self.rate_limit_calls if call_time > cutoff
        ]

        if len(self.rate_limit_calls) >= self.rate_limit_max_calls:
            wait_time = (
                self.rate_limit_calls[0] - cutoff
            ).total_seconds() + 1
            logger.warning(
                f"Rate limit approaching. Waiting {wait_time:.1f}s before next call"
            )
            asyncio.sleep(wait_time)

        self.rate_limit_calls.append(now)

    async def get_ohlcv(
        self,
        symbol: str,
        timeframe: str,
        limit: int = 100,
    ) -> List[List]:
        """
        Fetch OHLCV (candlestick) data.

        Args:
            symbol: Trading pair (e.g., 'BTC/USDT')
            timeframe: Timeframe (e.g., '15m', '1h', '1d')
            limit: Number of candles to fetch

        Returns:
            List of OHLCV candles

        Raises:
            Exception: If API call fails
        """
        self._check_rate_limit()

        try:
            if self.paper_trading:
                logger.debug(f"[PAPER] Fetching OHLCV: {symbol} {timeframe}")
                return await self._generate_mock_ohlcv(symbol, timeframe, limit)

            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            logger.debug(f"Fetched {len(ohlcv)} candles for {symbol} {timeframe}")
            return ohlcv

        except ccxt.NetworkError as e:
            logger.error(f"Network error fetching OHLCV: {str(e)}")
            raise
        except ccxt.ExchangeError as e:
            logger.error(f"Exchange error fetching OHLCV: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching OHLCV: {str(e)}")
            raise

    async def get_balance(self) -> Dict[str, Dict[str, float]]:
        """
        Fetch account balance.

        Returns:
            Balance dictionary with 'free', 'used', 'total' for each currency

        Raises:
            Exception: If API call fails
        """
        self._check_rate_limit()

        try:
            if self.paper_trading:
                logger.debug("[PAPER] Fetching balance")
                return self._generate_mock_balance()

            balance = self.exchange.fetch_balance()
            logger.debug(f"Fetched balance for {len(balance)} currencies")
            return balance

        except ccxt.AuthenticationError as e:
            logger.error(f"Authentication error: Invalid API credentials")
            raise
        except Exception as e:
            logger.error(f"Error fetching balance: {str(e)}")
            raise

    async def place_market_order(
        self,
        symbol: str,
        side: str,
        amount: float,
    ) -> Dict[str, Any]:
        """
        Place a market order.

        Args:
            symbol: Trading pair (e.g., 'BTC/USDT')
            side: 'buy' or 'sell'
            amount: Amount to trade

        Returns:
            Order details

        Raises:
            Exception: If order fails
        """
        self._check_rate_limit()

        if self.paper_trading:
            logger.info(f"[PAPER] Market order: {side} {amount} {symbol}")
            return self._generate_mock_order(symbol, side, amount)

        try:
            order = self.exchange.create_market_order(symbol, side, amount)
            logger.info(f"Market order placed: {side} {amount} {symbol}")
            return order

        except ccxt.InsufficientBalance as e:
            logger.error(f"Insufficient balance: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error placing market order: {str(e)}")
            raise

    async def place_limit_order(
        self,
        symbol: str,
        side: str,
        amount: float,
        price: float,
    ) -> Dict[str, Any]:
        """
        Place a limit order.

        Args:
            symbol: Trading pair
            side: 'buy' or 'sell'
            amount: Amount to trade
            price: Limit price

        Returns:
            Order details
        """
        self._check_rate_limit()

        if self.paper_trading:
            logger.info(f"[PAPER] Limit order: {side} {amount} {symbol} @ {price}")
            return self._generate_mock_order(symbol, side, amount, price)

        try:
            order = self.exchange.create_limit_order(symbol, side, amount, price)
            logger.info(f"Limit order placed: {side} {amount} {symbol} @ {price}")
            return order

        except Exception as e:
            logger.error(f"Error placing limit order: {str(e)}")
            raise

    async def cancel_order(self, symbol: str, order_id: str) -> Dict[str, Any]:
        """Cancel an existing order."""
        self._check_rate_limit()

        try:
            order = self.exchange.cancel_order(order_id, symbol)
            logger.info(f"Order cancelled: {order_id}")
            return order

        except Exception as e:
            logger.error(f"Error cancelling order: {str(e)}")
            raise

    async def get_open_orders(self, symbol: str) -> List[Dict[str, Any]]:
        """Get list of open orders."""
        self._check_rate_limit()

        try:
            orders = self.exchange.fetch_open_orders(symbol)
            logger.debug(f"Fetched {len(orders)} open orders for {symbol}")
            return orders

        except Exception as e:
            logger.error(f"Error fetching open orders: {str(e)}")
            raise

    @staticmethod
    async def _generate_mock_ohlcv(
        symbol: str, timeframe: str, limit: int
    ) -> List[List]:
        """Generate mock OHLCV data for paper trading."""
        import numpy as np

        base_price = 45000 if "BTC" in symbol else 2500
        ohlcv = []

        for i in range(limit):
            timestamp = int((datetime.now() - timedelta(minutes=(limit - i) * 15)).timestamp()) * 1000
            open_price = base_price + np.random.uniform(-100, 100)
            close_price = open_price + np.random.uniform(-50, 50)
            high_price = max(open_price, close_price) + np.random.uniform(0, 50)
            low_price = min(open_price, close_price) - np.random.uniform(0, 50)
            volume = np.random.uniform(10, 100)

            ohlcv.append([timestamp, open_price, high_price, low_price, close_price, volume])

        return ohlcv

    @staticmethod
    def _generate_mock_balance() -> Dict[str, Dict[str, float]]:
        """Generate mock balance for paper trading."""
        return {
            "BTC": {"free": 1.0, "used": 0.0, "total": 1.0},
            "USDT": {"free": 50000.0, "used": 0.0, "total": 50000.0},
            "free": {"total": 50000.0},
            "used": {"total": 0.0},
            "total": {"total": 50000.0},
        }

    @staticmethod
    def _generate_mock_order(
        symbol: str, side: str, amount: float, price: Optional[float] = None
    ) -> Dict[str, Any]:
        """Generate mock order for paper trading."""
        import uuid

        return {
            "id": str(uuid.uuid4())[:8],
            "symbol": symbol,
            "side": side,
            "amount": amount,
            "price": price or 45000,
            "type": "limit" if price else "market",
            "status": "closed",
            "timestamp": int(datetime.now().timestamp()) * 1000,
            "datetime": datetime.now().isoformat(),
        }
