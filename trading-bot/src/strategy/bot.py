"""
Trading Bot Engine - Main Trading Logic
Orchestrates signal generation, validation, order execution, and position management.
"""

import asyncio
from typing import Optional, Dict, Any
from datetime import datetime
import pandas as pd
from src.utils.logger import setup_logger
from src.exchange.connector import ExchangeConnector
from src.exchange.mt5_connector import MetaTrader5Connector
from src.indicators.ichimoku import IchimokuIndicator
from src.indicators.sentiment import SentimentAnalyzer
from src.risk.management import RiskManager, Position
from src.utils.config import Settings

logger = setup_logger("trading_bot")


class TradingBot:
    """
    Main trading bot that orchestrates everything:
    - Data fetching
    - Ichimoku signal generation
    - Sentiment validation
    - Risk management
    - Order execution
    """

    def __init__(self, settings: Settings, use_mt5: bool = False, mt5_account: Optional[int] = None):
        """
        Initialize trading bot.
        
        Args:
            settings: Configuration settings
            use_mt5: Whether to use MetaTrader5 connector instead of CCXT
            mt5_account: MT5 account number (required if use_mt5=True)
        """
        self.settings = settings
        self.use_mt5 = use_mt5
        
        # Initialize appropriate exchange connector
        if use_mt5:
            if not mt5_account:
                raise ValueError("MT5 account number required when use_mt5=True")
            self.exchange = MetaTrader5Connector(account_number=mt5_account)
            logger.info(f"Trading Bot initialized with MetaTrader5 | Account: {mt5_account}")
        else:
            self.exchange = ExchangeConnector(settings)
            logger.info(f"Trading Bot initialized: {settings.exchange_name} | Paper: {settings.paper_trading}")
        
        self.ichimoku = IchimokuIndicator(
            tenkan_period=settings.tenkan_period,
            kijun_period=settings.kijun_period,
            senkou_b_period=settings.senkou_span_b_period,
            chikou_period=settings.chikou_period,
        )
        self.sentiment = SentimentAnalyzer()
        self.risk_manager = RiskManager(
            account_balance=10000,
            max_position_percent=settings.position_size_percent,
            max_daily_loss_percent=settings.max_daily_loss_percent,
        )

        self.trade_history = []

    async def analyze_signal(self) -> Dict[str, Any]:
        """
        Complete signal analysis:
        1. Fetch market data
        2. Calculate Ichimoku
        3. Generate Ichimoku signal
        4. Analyze sentiment
        5. Validate signal with sentiment
        6. Return combined analysis
        """
        logger.debug("Starting signal analysis...")

        try:
            # Fetch OHLCV data
            ohlcv = await self.exchange.get_ohlcv(
                symbol=self.settings.trading_pair,
                timeframe=self.settings.timeframe,
                limit=100,
            )

            # Convert to DataFrame
            df = pd.DataFrame(
                ohlcv,
                columns=["timestamp", "Open", "High", "Low", "Close", "Volume"],
            )
            df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")

            # Calculate Ichimoku
            df = self.ichimoku.calculate(df)

            # Get Ichimoku signal
            ichimoku_signal = IchimokuIndicator.generate_signal(df)
            support, resistance = IchimokuIndicator.get_support_resistance(df)

            # Analyze market sentiment
            price_data = {
                "Close": df["Close"].tolist(),
                "Volume": df["Volume"].tolist(),
            }
            sentiment_analysis = self.sentiment.analyze_market_sentiment(
                self.settings.trading_pair,
                price_data,
            )

            # Validate signal with sentiment
            validated_signal = self.sentiment.validate_signal_with_sentiment(
                ichimoku_signal=ichimoku_signal["signal"],
                ichimoku_strength=ichimoku_signal["strength"],
                sentiment_score=sentiment_analysis["overall_sentiment"],
            )

            # Compile complete analysis
            analysis = {
                "timestamp": datetime.now().isoformat(),
                "symbol": self.settings.trading_pair,
                "price": ichimoku_signal["price"],
                "ichimoku": ichimoku_signal,
                "sentiment": sentiment_analysis,
                "validated_signal": validated_signal,
                "support": support,
                "resistance": resistance,
                "dataframe": df,
            }

            logger.info(
                f"Signal: {validated_signal['final_signal']} "
                f"(Ichimoku: {ichimoku_signal['strength']:.0f}% + "
                f"Sentiment Boost: +{validated_signal['confidence_boost']:.0f}% = "
                f"Final: {validated_signal['final_strength']:.0f}%)"
            )

            return analysis

        except Exception as e:
            logger.error(f"Error during signal analysis: {str(e)}")
            raise

    async def execute_trade(self, analysis: Dict[str, Any]) -> Optional[str]:
        """
        Execute trade based on signal analysis.
        
        Returns:
            Order ID if trade executed, None otherwise
        """
        signal = analysis["validated_signal"]
        signal_name = signal["final_signal"]
        signal_strength = signal["final_strength"]

        logger.info(f"Evaluating trade: {signal_name} ({signal_strength:.0f}%)")

        # Check if signal is strong enough to trade
        if signal_strength < 50:
            logger.info(f"Signal too weak ({signal_strength:.0f}%) - skipping")
            return None

        # Check if we can open position
        can_trade, reason = self.risk_manager.can_open_position(self.settings.trading_pair)
        if not can_trade:
            logger.warning(f"Cannot trade: {reason}")
            return None

        # Extract price and support/resistance
        price = analysis["price"]
        support = analysis["support"]
        resistance = analysis["resistance"]

        try:
            # BUY signals
            if "BUY" in signal_name:
                logger.info(f"[BUY] SIGNAL: {signal_name} ({signal_strength:.0f}%)")

                # Calculate position size
                stop_loss = support * 0.99  # Just below support
                position_size = self.risk_manager.calculate_position_size(
                    symbol=self.settings.trading_pair,
                    entry_price=price,
                    stop_loss=stop_loss,
                )

                if position_size <= 0:
                    logger.warning("Position size calculation failed")
                    return None

                # Calculate take profit
                sl, tp = self.risk_manager.calculate_stop_loss_take_profit(
                    entry_price=price,
                    side="buy",
                    risk_reward_ratio=2.0,
                )

                # Place order
                if self.settings.paper_trading:
                    logger.info(f"[PAPER] BUY {position_size:.8f} {self.settings.trading_pair} @ {price:.2f}")
                    order = await self.exchange.place_market_order(
                        symbol=self.settings.trading_pair,
                        side="buy",
                        amount=position_size,
                    )
                else:
                    logger.warning("[WARNING] LIVE TRADING - Place order with caution!")
                    order = await self.exchange.place_market_order(
                        symbol=self.settings.trading_pair,
                        side="buy",
                        amount=position_size,
                    )

                # Track position
                position = Position(
                    symbol=self.settings.trading_pair,
                    entry_price=price,
                    amount=position_size,
                    side="buy",
                    entry_time=datetime.now().isoformat(),
                    stop_loss=sl,
                    take_profit=tp,
                )

                added = self.risk_manager.add_position(position)
                if added:
                    logger.info(
                        f"Position opened: BUY {position_size:.8f} @ {price:.2f} "
                        f"(SL: {sl:.2f}, TP: {tp:.2f})"
                    )
                    return order.get("id", "PAPER_ORDER")

            # SELL signals
            elif "SELL" in signal_name:
                logger.info(f"[SELL] SIGNAL: {signal_name} ({signal_strength:.0f}%)")

                # Similar logic for selling
                stop_loss = resistance * 1.01
                position_size = self.risk_manager.calculate_position_size(
                    symbol=self.settings.trading_pair,
                    entry_price=price,
                    stop_loss=stop_loss,
                )

                if position_size <= 0:
                    logger.warning("Position size calculation failed")
                    return None

                sl, tp = self.risk_manager.calculate_stop_loss_take_profit(
                    entry_price=price,
                    side="sell",
                    risk_reward_ratio=2.0,
                )

                if self.settings.paper_trading:
                    logger.info(f"[PAPER] SELL {position_size:.8f} {self.settings.trading_pair} @ {price:.2f}")
                    order = await self.exchange.place_market_order(
                        symbol=self.settings.trading_pair,
                        side="sell",
                        amount=position_size,
                    )
                else:
                    logger.warning("[WARNING] LIVE TRADING - Place order with caution!")
                    order = await self.exchange.place_market_order(
                        symbol=self.settings.trading_pair,
                        side="sell",
                        amount=position_size,
                    )

                position = Position(
                    symbol=self.settings.trading_pair,
                    entry_price=price,
                    amount=position_size,
                    side="sell",
                    entry_time=datetime.now().isoformat(),
                    stop_loss=sl,
                    take_profit=tp,
                )

                added = self.risk_manager.add_position(position)
                if added:
                    logger.info(
                        f"Position opened: SELL {position_size:.8f} @ {price:.2f} "
                        f"(SL: {sl:.2f}, TP: {tp:.2f})"
                    )
                    return order.get("id", "PAPER_ORDER")

            else:
                logger.info(f"NEUTRAL signal - no trade")
                return None

        except Exception as e:
            logger.error(f"Error executing trade: {str(e)}")
            return None

    async def manage_positions(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Manage open positions:
        - Check stop-loss
        - Check take-profit
        - Close positions if needed
        """
        stats = self.risk_manager.get_portfolio_stats()

        if stats["open_positions"] == 0:
            return {"action": "NONE", "message": "No open positions"}

        current_price = analysis["price"]
        closed_trades = []

        for symbol, position in list(self.risk_manager.open_positions.items()):
            should_close = False
            reason = ""

            # Check stop loss
            if position.side == "buy" and current_price <= position.stop_loss:
                should_close = True
                reason = "STOP_LOSS_HIT"
            elif position.side == "sell" and current_price >= position.stop_loss:
                should_close = True
                reason = "STOP_LOSS_HIT"

            # Check take profit
            if position.side == "buy" and current_price >= position.take_profit:
                should_close = True
                reason = "TAKE_PROFIT_HIT"
            elif position.side == "sell" and current_price <= position.take_profit:
                should_close = True
                reason = "TAKE_PROFIT_HIT"

            if should_close:
                logger.info(f"Closing position: {symbol} ({reason}) @ {current_price:.2f}")

                pnl = self.risk_manager.close_position(symbol, current_price)

                if pnl:
                    closed_trades.append({
                        "symbol": symbol,
                        "reason": reason,
                        "pnl": pnl,
                        "pnl_percent": (pnl / position.notional_value * 100) if position.notional_value else 0,
                    })
                    
                    self.trade_history.append({
                        "timestamp": datetime.now().isoformat(),
                        "symbol": symbol,
                        "entry_price": position.entry_price,
                        "exit_price": current_price,
                        "side": position.side,
                        "amount": position.amount,
                        "pnl": pnl,
                        "reason": reason,
                    })

        return {
            "action": "CLOSED" if closed_trades else "NONE",
            "closed_positions": closed_trades,
            "portfolio_stats": stats,
        }

    async def run_trading_cycle(self) -> Dict[str, Any]:
        """
        Execute one complete trading cycle:
        1. Analyze signals
        2. Execute trades
        3. Manage open positions
        """
        logger.info("=" * 60)
        logger.info("TRADING CYCLE START")
        logger.info("=" * 60)

        try:
            # Analyze signals
            analysis = await self.analyze_signal()

            # Manage existing positions
            position_management = await self.manage_positions(analysis)

            # Execute new trades
            trade_execution = await self.execute_trade(analysis)

            # Get portfolio stats
            portfolio_stats = self.risk_manager.get_portfolio_stats()

            cycle_result = {
                "timestamp": datetime.now().isoformat(),
                "analysis": analysis,
                "position_management": position_management,
                "trade_execution": "SUCCESS" if trade_execution else "SKIPPED",
                "portfolio_stats": portfolio_stats,
            }

            # Log summary
            logger.info(
                f"Portfolio: ${portfolio_stats['balance']:.2f} | "
                f"Positions: {portfolio_stats['open_positions']} | "
                f"Daily Trades: {portfolio_stats['daily_trades']} | "
                f"Drawdown: {portfolio_stats['drawdown_percent']:.2f}%"
            )

            logger.info("TRADING CYCLE COMPLETE")
            logger.info("=" * 60)

            return cycle_result

        except Exception as e:
            logger.error(f"Trading cycle error: {str(e)}")
            raise

    async def run_continuous(self, interval_seconds: int = 60, max_cycles: Optional[int] = None):
        """
        Run trading bot continuously.
        
        Args:
            interval_seconds: Seconds between trading cycles
            max_cycles: Max cycles (None = infinite)
        """
        cycle_count = 0

        logger.info(f"Starting continuous trading (interval: {interval_seconds}s)")

        try:
            while True:
                if max_cycles and cycle_count >= max_cycles:
                    logger.info(f"Max cycles ({max_cycles}) reached - stopping")
                    break

                cycle_count += 1
                logger.info(f"\n--- CYCLE {cycle_count} ---")

                try:
                    await self.run_trading_cycle()
                except Exception as e:
                    logger.error(f"Cycle error: {str(e)}")

                # Wait for next cycle
                if max_cycles and cycle_count >= max_cycles:
                    break

                logger.info(f"Next cycle in {interval_seconds}s...")
                await asyncio.sleep(interval_seconds)

        except KeyboardInterrupt:
            logger.info("Trading bot stopped by user")
        except Exception as e:
            logger.error(f"Fatal error in continuous trading: {str(e)}")

    def export_trade_history(self, filename: str = "trade_history.csv") -> str:
        """
        Export trade history to CSV file.
        
        Args:
            filename: Output filename
            
        Returns:
            Path to exported file
        """
        if not self.trade_history:
            logger.warning("No trades to export")
            return ""

        df = pd.DataFrame(self.trade_history)
        filepath = f"logs/{filename}"

        try:
            df.to_csv(filepath, index=False)
            logger.info(f"Trade history exported to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error exporting trades: {str(e)}")
            return ""
