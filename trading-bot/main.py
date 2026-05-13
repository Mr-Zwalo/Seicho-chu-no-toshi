"""
Main entry point for the Ichimoku Trading Bot.
Phase 3 Complete: Trading Engine + Sentiment Analysis
"""

import asyncio
import argparse
from pathlib import Path
from src.utils.config import load_config
from src.utils.logger import setup_logger
from src.strategy.bot import TradingBot

logger = setup_logger("main", log_file="logs/trading_bot.log")


async def main():
    """Main entry point for trading bot."""
    parser = argparse.ArgumentParser(description="Ichimoku Trading Bot with Sentiment Analysis")
    parser.add_argument(
        "--mode",
        choices=["demo", "paper", "live"],
        default="demo",
        help="Trading mode: demo (analysis only), paper (simulated), or live (real)",
    )
    parser.add_argument(
        "--cycles",
        type=int,
        default=1,
        help="Number of trading cycles to run (for paper/demo modes)",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=300,
        help="Interval in seconds between trading cycles (continuous mode)",
    )
    parser.add_argument(
        "--continuous",
        action="store_true",
        help="Run continuous trading loop (overrides --cycles)",
    )
    parser.add_argument("--config", default=".env", help="Config file path")
    parser.add_argument(
        "--export",
        help="Export trade history to CSV file",
    )

    args = parser.parse_args()

    try:
        # Load configuration
        config = load_config(args.config)

        # Initialize trading bot
        bot = TradingBot(config)

        logger.info("=" * 70)
        logger.info(f"Ichimoku Trading Bot - Phase 3 Complete (with Sentiment Analysis)")
        logger.info(f"Mode: {args.mode.upper()} | Exchange: {config.exchange_name}")
        logger.info(f"Pair: {config.trading_pair} | Timeframe: {config.timeframe}")
        logger.info("=" * 70)

        if args.mode == "demo":
            # Demo mode: Analyze once, show signals
            logger.info("\n--- DEMO MODE: Single Market Analysis ---")
            analysis = await bot.analyze_signal()
            
            logger.info(f"\nIchimoku Signal: {analysis['ichimoku']['signal']}")
            logger.info(f"Signal Strength: {analysis['ichimoku']['strength']:.0f}%")
            logger.info(f"Reasons: {', '.join(analysis['ichimoku']['reasons'])}")
            
            logger.info(f"\nPrice: ${analysis['price']:.2f}")
            logger.info(f"Support: ${analysis['support']:.2f}")
            logger.info(f"Resistance: ${analysis['resistance']:.2f}")
            
            if 'sentiment' in analysis and analysis['sentiment']:
                logger.info(f"\nSentiment Analysis:")
                logger.info(f"  Overall Score: {analysis['sentiment'].get('overall_sentiment', 0):.2f}")
                logger.info(f"  Sentiment Strength: {analysis['sentiment'].get('sentiment_strength', 0):.1f}%")
                logger.info(f"  Recommendation: {analysis['sentiment'].get('recommendation', 'UNKNOWN')}")
            
            if 'validated_signal' in analysis:
                logger.info(f"\nValidated Signal (Ichimoku + Sentiment):")
                logger.info(f"  Final Signal: {analysis['validated_signal']['final_signal']}")
                logger.info(f"  Final Strength: {analysis['validated_signal']['final_strength']:.0f}%")
                logger.info(f"  Confidence Boost: +{analysis['validated_signal']['confidence_boost']:.0f}%")

        elif args.mode == "paper":
            # Paper trading mode: Simulated trading
            logger.info(f"\n--- PAPER TRADING MODE: {args.cycles} Cycles ---")
            if args.continuous:
                logger.info(f"Continuous mode: Running with {args.interval}s interval")
                await bot.run_continuous(
                    interval_seconds=args.interval,
                    max_cycles=None  # Run until interrupted
                )
            else:
                for cycle in range(args.cycles):
                    logger.info(f"\n[Cycle {cycle + 1}/{args.cycles}]")
                    await bot.run_trading_cycle()
                    if cycle < args.cycles - 1:
                        await asyncio.sleep(2)

        elif args.mode == "live":
            logger.warning("\nLIVE TRADING MODE")
            logger.warning("Real trades will be executed with real funds")
            logger.warning("Ensure you have tested thoroughly in PAPER mode first")
            
            confirm = input("\nType 'yes' to confirm live trading: ").strip().lower()
            if confirm == "yes":
                logger.info("Starting live trading...")
                if args.continuous:
                    logger.info(f"Continuous mode: Running with {args.interval}s interval")
                    await bot.run_continuous(
                        interval_seconds=args.interval,
                        max_cycles=None
                    )
                else:
                    for cycle in range(args.cycles):
                        logger.info(f"\n[Live Cycle {cycle + 1}/{args.cycles}]")
                        await bot.run_trading_cycle()
                        if cycle < args.cycles - 1:
                            await asyncio.sleep(args.interval)
            else:
                logger.info("Live trading cancelled by user")

        # Export trade history if requested
        if args.export:
            export_path = bot.export_trade_history(args.export)
            logger.info(f"Trade history exported to: {export_path}")

        logger.info("\nTrading bot execution completed successfully")

    except KeyboardInterrupt:
        logger.warning("\nBot interrupted by user (Ctrl+C)")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    asyncio.run(main())
