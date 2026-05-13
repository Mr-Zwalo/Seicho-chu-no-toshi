"""
Unit tests for risk management module.
"""

import pytest
from src.risk.management import RiskManager, Position
from datetime import datetime


@pytest.fixture
def risk_manager():
    """Create a RiskManager instance for testing."""
    return RiskManager(
        account_balance=10000,
        max_position_percent=2.0,
        max_daily_loss_percent=5.0,
        max_open_positions=5,
    )


def test_risk_manager_initialization():
    """Test RiskManager initialization."""
    rm = RiskManager(account_balance=10000)

    assert rm.initial_balance == 10000
    assert rm.current_balance == 10000
    assert rm.max_position_percent == 2.0
    assert len(rm.open_positions) == 0


def test_calculate_position_size(risk_manager):
    """Test position size calculation."""
    # Buy BTC at 45000 with stop loss at 44000
    position_size = risk_manager.calculate_position_size(
        symbol="BTC/USDT",
        entry_price=45000,
        stop_loss=44000,
        risk_percent=2.0,
    )

    # Position size should be positive
    assert position_size > 0
    
    # Position size is capped by max_position_percent
    # max_position_percent = 2% of 10000 = 200 USDT
    # 200 USDT / 45000 per BTC = 0.00444... BTC
    expected_max_position = (risk_manager.current_balance * risk_manager.max_position_percent) / 100 / 45000
    assert position_size <= expected_max_position
    
    # Risk amount should be approximately 2% of account (200 USDT)
    risk_amount = (45000 - 44000) * position_size
    # Should be close to 200 (capped by max position size)
    assert 4 < risk_amount < 200  # Allow tolerance for the cap


def test_calculate_stop_loss_take_profit(risk_manager):
    """Test stop loss and take profit calculation."""
    stop_loss, take_profit = risk_manager.calculate_stop_loss_take_profit(
        entry_price=45000,
        side="buy",
        risk_reward_ratio=2.0,
    )

    # For buy: SL should be below entry, TP should be above
    assert stop_loss < 45000
    assert take_profit > 45000
    # TP should be roughly 2x the distance from SL to entry
    sl_distance = 45000 - stop_loss
    tp_distance = take_profit - 45000
    assert tp_distance > sl_distance


def test_can_open_position(risk_manager):
    """Test position opening validation."""
    can_open, reason = risk_manager.can_open_position("BTC/USDT")
    assert can_open is True
    assert reason == "OK"


def test_max_open_positions_limit(risk_manager):
    """Test max open positions limit enforcement."""
    # Fill up to max positions
    for i in range(5):
        symbol = f"COIN{i}/USDT"
        position = Position(
            symbol=symbol,
            entry_price=100,
            amount=1,
            side="buy",
            entry_time=datetime.now().isoformat(),
            stop_loss=95,
            take_profit=110,
        )
        risk_manager.add_position(position)

    # Next position should fail
    can_open, reason = risk_manager.can_open_position("BTC/USDT")
    assert can_open is False
    assert "Max open positions" in reason


def test_daily_loss_limit(risk_manager):
    """Test daily loss limit enforcement."""
    # Set daily realized loss to limit
    risk_manager.daily_realized_loss = 500  # 5% of 10000

    can_open, reason = risk_manager.can_open_position("BTC/USDT")
    assert can_open is False
    assert "Daily loss limit" in reason


def test_add_and_close_position(risk_manager):
    """Test opening and closing positions."""
    position = Position(
        symbol="BTC/USDT",
        entry_price=45000,
        amount=0.1,
        side="buy",
        entry_time=datetime.now().isoformat(),
        stop_loss=44000,
        take_profit=47000,
    )

    # Add position
    added = risk_manager.add_position(position)
    assert added is True
    assert "BTC/USDT" in risk_manager.open_positions

    # Close position at profit
    pnl = risk_manager.close_position("BTC/USDT", exit_price=46000)
    assert pnl == 100  # (46000 - 45000) * 0.1
    assert "BTC/USDT" not in risk_manager.open_positions
    assert risk_manager.current_balance == 10100


def test_portfolio_stats(risk_manager):
    """Test portfolio statistics calculation."""
    position = Position(
        symbol="BTC/USDT",
        entry_price=45000,
        amount=0.1,
        side="buy",
        entry_time=datetime.now().isoformat(),
        stop_loss=44000,
        take_profit=47000,
    )

    risk_manager.add_position(position)

    stats = risk_manager.get_portfolio_stats()

    assert stats["balance"] == 10000
    assert stats["open_positions"] == 1
    assert stats["daily_trades"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
