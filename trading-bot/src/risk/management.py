"""
Risk management module.
Handles position sizing, stop-losses, and portfolio protection.
"""

from typing import Dict, Tuple, Optional
from dataclasses import dataclass
from src.utils.logger import setup_logger

logger = setup_logger("risk_management")


@dataclass
class Position:
    """Represents an open trading position."""

    symbol: str
    entry_price: float
    amount: float
    side: str  # 'buy' or 'sell'
    entry_time: str
    stop_loss: float
    take_profit: float
    risk_reward_ratio: float = 0.0

    @property
    def notional_value(self) -> float:
        """Calculate notional value of position."""
        return self.entry_price * self.amount

    @property
    def risk_amount(self) -> float:
        """Calculate risk amount from entry to stop loss."""
        return abs(self.entry_price - self.stop_loss) * self.amount

    @property
    def profit_potential(self) -> float:
        """Calculate profit potential from entry to take profit."""
        return abs(self.take_profit - self.entry_price) * self.amount


class RiskManager:
    """Manages portfolio risk and position sizing."""

    def __init__(
        self,
        account_balance: float,
        max_position_percent: float = 2.0,
        max_daily_loss_percent: float = 5.0,
        max_open_positions: int = 5,
        default_risk_reward: float = 2.0,
    ):
        """
        Initialize risk manager.

        Args:
            account_balance: Starting account balance
            max_position_percent: Max % of account per position (default: 2%)
            max_daily_loss_percent: Max daily loss before stopping (default: 5%)
            max_open_positions: Maximum concurrent positions
            default_risk_reward: Default risk/reward ratio
        """
        self.initial_balance = account_balance
        self.current_balance = account_balance
        self.max_position_percent = max_position_percent
        self.max_daily_loss_percent = max_daily_loss_percent
        self.max_open_positions = max_open_positions
        self.default_risk_reward = default_risk_reward

        self.open_positions: Dict[str, Position] = {}
        self.closed_positions = []
        self.daily_realized_loss = 0.0
        self.daily_trades = 0

    def calculate_position_size(
        self,
        symbol: str,
        entry_price: float,
        stop_loss: float,
        risk_percent: Optional[float] = None,
    ) -> float:
        """
        Calculate optimal position size based on risk management rules.

        Uses Kelly Criterion-inspired approach:
        Position Size = (Account % / Risk per trade) × Account Balance

        Args:
            symbol: Trading pair
            entry_price: Entry price
            stop_loss: Stop loss price
            risk_percent: Optional override of risk percentage

        Returns:
            Position size (amount to trade)
        """
        risk_percent = risk_percent or self.max_position_percent

        # Risk per trade in currency
        risk_per_trade = (self.current_balance * risk_percent) / 100

        # Distance to stop loss
        stop_distance = abs(entry_price - stop_loss)

        if stop_distance == 0:
            logger.warning(f"Stop loss equal to entry price for {symbol}")
            return 0

        # Calculate position size
        position_size = risk_per_trade / stop_distance

        # Validate against max position size
        max_position_value = (self.current_balance * self.max_position_percent) / 100
        max_position_amount = max_position_value / entry_price

        if position_size > max_position_amount:
            position_size = max_position_amount
            logger.debug(f"Position size capped at {position_size} for {symbol}")

        return round(position_size, 8)  # 8 decimals for crypto

    def calculate_stop_loss_take_profit(
        self,
        entry_price: float,
        side: str,
        atr_value: Optional[float] = None,
        risk_reward_ratio: Optional[float] = None,
    ) -> Tuple[float, float]:
        """
        Calculate stop loss and take profit levels.

        Args:
            entry_price: Entry price
            side: 'buy' or 'sell'
            atr_value: Optional ATR (Average True Range) for SL calculation
            risk_reward_ratio: Risk/reward ratio (default: 2.0)

        Returns:
            Tuple of (stop_loss, take_profit)
        """
        risk_reward = risk_reward_ratio or self.default_risk_reward

        # Simple approach: Use percentage-based stops
        stop_percent = 2.0  # 2% stop loss

        if side == "buy":
            stop_loss = entry_price * (1 - stop_percent / 100)
            take_profit = entry_price * (1 + (stop_percent * risk_reward) / 100)
        else:  # sell
            stop_loss = entry_price * (1 + stop_percent / 100)
            take_profit = entry_price * (1 - (stop_percent * risk_reward) / 100)

        return round(stop_loss, 8), round(take_profit, 8)

    def can_open_position(self, symbol: str) -> Tuple[bool, str]:
        """
        Check if new position can be opened.

        Args:
            symbol: Trading pair

        Returns:
            Tuple of (can_trade, reason)
        """
        # Check daily loss limit
        daily_loss_limit = (self.initial_balance * self.max_daily_loss_percent) / 100
        if self.daily_realized_loss >= daily_loss_limit:
            return False, "Daily loss limit reached"

        # Check max open positions
        if len(self.open_positions) >= self.max_open_positions:
            return False, f"Max open positions ({self.max_open_positions}) reached"

        # Check if already have position in this symbol
        if symbol in self.open_positions:
            return False, f"Position already open in {symbol}"

        return True, "OK"

    def add_position(self, position: Position) -> bool:
        """
        Add a new open position.

        Args:
            position: Position to add

        Returns:
            True if added successfully
        """
        can_trade, reason = self.can_open_position(position.symbol)

        if not can_trade:
            logger.warning(f"Cannot open position in {position.symbol}: {reason}")
            return False

        self.open_positions[position.symbol] = position
        self.daily_trades += 1

        logger.info(
            f"Position opened: {position.side} {position.amount} {position.symbol} "
            f"@ {position.entry_price} (SL: {position.stop_loss}, TP: {position.take_profit})"
        )

        return True

    def close_position(self, symbol: str, exit_price: float) -> Optional[float]:
        """
        Close an open position and calculate P&L.

        Args:
            symbol: Trading pair
            exit_price: Exit price

        Returns:
            Realized P&L or None if position not found
        """
        if symbol not in self.open_positions:
            logger.warning(f"No open position for {symbol}")
            return None

        position = self.open_positions[symbol]

        # Calculate P&L
        if position.side == "buy":
            pnl = (exit_price - position.entry_price) * position.amount
        else:  # sell
            pnl = (position.entry_price - exit_price) * position.amount

        # Update balance and tracking
        self.current_balance += pnl
        if pnl < 0:
            self.daily_realized_loss += abs(pnl)

        self.closed_positions.append({**position.__dict__, "exit_price": exit_price, "pnl": pnl})
        del self.open_positions[symbol]

        logger.info(
            f"Position closed: {symbol} @ {exit_price} | "
            f"P&L: {pnl:.2f} ({(pnl / position.notional_value * 100):.2f}%)"
        )

        return pnl

    def get_portfolio_stats(self) -> Dict:
        """
        Get current portfolio statistics.

        Returns:
            Dictionary with portfolio metrics
        """
        open_notional = sum(p.notional_value for p in self.open_positions.values())
        unrealized_pnl = sum(
            (p.entry_price - p.entry_price) * p.amount for p in self.open_positions.values()
        )

        realized_pnl = sum(p["pnl"] for p in self.closed_positions)

        return {
            "balance": self.current_balance,
            "open_positions": len(self.open_positions),
            "open_notional": open_notional,
            "daily_trades": self.daily_trades,
            "daily_realized_loss": self.daily_realized_loss,
            "total_realized_pnl": realized_pnl,
            "total_unrealized_pnl": unrealized_pnl,
            "drawdown_percent": ((self.initial_balance - self.current_balance) / self.initial_balance * 100),
        }
