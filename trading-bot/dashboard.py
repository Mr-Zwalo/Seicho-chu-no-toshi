"""
Trading Bot Dashboard - Web Interface for Real-Time Monitoring
Features:
- Live price charts with Ichimoku indicators
- Trade history and analysis
- Portfolio performance tracking
- Bot status and configuration display
"""

import asyncio
import json
from datetime import datetime, timedelta
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import pandas as pd
import numpy as np
import threading
from pathlib import Path

from src.utils.config import load_config
from src.utils.logger import setup_logger
from src.strategy.bot import TradingBot
from src.indicators.ichimoku import IchimokuIndicator

logger = setup_logger("dashboard", log_file="logs/dashboard.log")

app = Flask(__name__)
CORS(app)

# Global state
dashboard_state = {
    "bot": None,
    "config": None,
    "last_analysis": None,
    "trade_history": [],
    "current_price": None,
    "ohlcv_data": None,
    "running": False,
    "uptime": datetime.now(),
}


def load_trade_history():
    """Load trade history from CSV file if it exists."""
    trade_file = Path("trade_history.csv")
    if trade_file.exists():
        try:
            df = pd.read_csv(trade_file)
            dashboard_state["trade_history"] = df.to_dict("records")
            return df
        except Exception as e:
            logger.error(f"Error loading trade history: {str(e)}")
    return pd.DataFrame()


def format_ohlcv_for_chart(ohlcv_data):
    """Format OHLCV data for Plotly chart."""
    if ohlcv_data is None or len(ohlcv_data) == 0:
        return []
    
    df = pd.DataFrame(
        ohlcv_data,
        columns=["timestamp", "Open", "High", "Low", "Close", "Volume"],
    )
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    
    return df


async def background_analysis():
    """Run continuous market analysis in background."""
    logger.info("Background analysis loop started")
    
    while True:
        try:
            if not dashboard_state["running"]:
                await asyncio.sleep(1)
                continue
            
            if dashboard_state["bot"] is None:
                logger.warning("Bot is None, skipping analysis")
                await asyncio.sleep(5)
                continue
            
            logger.debug("Starting analysis cycle...")
            
            # Perform analysis
            analysis = await dashboard_state["bot"].analyze_signal()
            
            logger.debug(f"Analysis complete: {analysis.get('ichimoku', {}).get('signal')}")
            
            dashboard_state["last_analysis"] = {
                "timestamp": analysis.get("timestamp"),
                "symbol": analysis.get("symbol"),
                "price": analysis.get("price"),
                "ichimoku_signal": analysis.get("ichimoku"),
                "sentiment": analysis.get("sentiment"),
                "validated_signal": analysis.get("validated_signal"),
                "support": analysis.get("support"),
                "resistance": analysis.get("resistance"),
            }
            
            # Store OHLCV for charting
            if "dataframe" in analysis:
                df = analysis["dataframe"]
                dashboard_state["ohlcv_data"] = df
                logger.debug(f"📈 Stored OHLCV: {len(df)} candles")
            else:
                logger.warning("No dataframe in analysis")
            
            dashboard_state["current_price"] = analysis.get("price")
            logger.info(f"💹 Price: {dashboard_state['current_price']}, Signal: {analysis.get('ichimoku', {}).get('signal')}")
            
        except Exception as e:
            logger.error(f"❌ Error in background analysis: {str(e)}", exc_info=True)
        
        await asyncio.sleep(10)  # Update every 10 seconds


@app.route("/")
def index():
    """Serve main dashboard page."""
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    """Get current bot status."""
    uptime = datetime.now() - dashboard_state["uptime"]
    uptime_str = str(uptime).split(".")[0]
    
    return jsonify({
        "running": dashboard_state["running"],
        "uptime": uptime_str,
        "exchange": dashboard_state["config"].exchange_name if dashboard_state["config"] else "N/A",
        "pair": dashboard_state["config"].trading_pair if dashboard_state["config"] else "N/A",
        "mode": "Paper" if dashboard_state["config"].paper_trading else "Live",
        "current_price": dashboard_state["current_price"],
    })


@app.route("/api/analysis")
def api_analysis():
    """Get latest market analysis."""
    if dashboard_state["last_analysis"] is None:
        return jsonify({"error": "No analysis yet"}), 400
    
    return jsonify(dashboard_state["last_analysis"])


@app.route("/api/chart")
def api_chart():
    """Get chart data (OHLCV with Ichimoku)."""
    if dashboard_state["ohlcv_data"] is None:
        return jsonify({"error": "No data yet"}), 400
    
    df = dashboard_state["ohlcv_data"]
    
    # Prepare data for chart
    chart_data = {
        "timestamp": df["timestamp"].astype(str).tolist(),
        "open": df["Open"].tolist(),
        "high": df["High"].tolist(),
        "low": df["Low"].tolist(),
        "close": df["Close"].tolist(),
        "volume": df["Volume"].tolist(),
    }
    
    # Add Ichimoku data if available
    if "Tenkan" in df.columns:
        chart_data["tenkan"] = df["Tenkan"].tolist()
        chart_data["kijun"] = df["Kijun"].tolist()
        chart_data["senkou_a"] = df["Senkou_A"].tolist()
        chart_data["senkou_b"] = df["Senkou_B"].tolist()
        chart_data["chikou"] = df["Chikou"].tolist()
    
    return jsonify(chart_data)


@app.route("/api/trades")
def api_trades():
    """Get trade history."""
    return jsonify({"trades": dashboard_state["trade_history"]})


@app.route("/api/trades/summary")
def api_trades_summary():
    """Get trade summary statistics."""
    if not dashboard_state["trade_history"]:
        return jsonify({
            "total_trades": 0,
            "winning_trades": 0,
            "losing_trades": 0,
            "win_rate": 0,
            "total_pnl": 0,
        })
    
    trades = dashboard_state["trade_history"]
    total_trades = len(trades)
    
    # Count winning/losing trades (if PnL column exists)
    winning_trades = 0
    total_pnl = 0
    
    if isinstance(trades, list):
        for trade in trades:
            if isinstance(trade, dict):
                pnl = trade.get("pnl", 0)
                if pnl > 0:
                    winning_trades += 1
                total_pnl += pnl
    
    losing_trades = total_trades - winning_trades
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    
    return jsonify({
        "total_trades": total_trades,
        "winning_trades": winning_trades,
        "losing_trades": losing_trades,
        "win_rate": round(win_rate, 2),
        "total_pnl": round(total_pnl, 2),
    })


@app.route("/api/start", methods=["POST"])
def api_start():
    """Start the trading bot."""
    try:
        if dashboard_state["running"]:
            return jsonify({"error": "Bot already running"}), 400
        
        if dashboard_state["bot"] is None:
            config = load_config()
            dashboard_state["config"] = config
            dashboard_state["bot"] = TradingBot(config)
        
        dashboard_state["running"] = True
        logger.info("[OK] Bot started - analysis loop is running")
        
        return jsonify({"status": "started"})
    except Exception as e:
        logger.error(f"Error starting bot: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route("/api/stop", methods=["POST"])
def api_stop():
    """Stop the trading bot."""
    dashboard_state["running"] = False
    logger.info("Dashboard: Bot stopped")
    return jsonify({"status": "stopped"})


@app.route("/api/config")
def api_config():
    """Get current configuration."""
    if dashboard_state["config"] is None:
        return jsonify({"error": "No config loaded"}), 400
    
    config = dashboard_state["config"]
    return jsonify({
        "exchange": config.exchange_name,
        "pair": config.trading_pair,
        "timeframe": config.timeframe,
        "paper_trading": config.paper_trading,
        "position_size_percent": config.position_size_percent,
        "max_daily_loss_percent": config.max_daily_loss_percent,
        "stop_loss_percent": config.stop_loss_percent,
        "take_profit_percent": config.take_profit_percent,
        "enable_sentiment": config.enable_sentiment,
    })


@app.route("/api/config", methods=["POST"])
def api_update_config():
    """Update configuration (limited fields)."""
    try:
        data = request.json
        config = dashboard_state["config"]
        
        # Only allow certain fields to be updated
        if "position_size_percent" in data:
            config.position_size_percent = float(data["position_size_percent"])
        if "max_daily_loss_percent" in data:
            config.max_daily_loss_percent = float(data["max_daily_loss_percent"])
        
        logger.info(f"Dashboard: Config updated - {data}")
        return jsonify({"status": "updated"})
    except Exception as e:
        logger.error(f"Error updating config: {str(e)}")
        return jsonify({"error": str(e)}), 500


def run_async_loop():
    """Run async event loop in separate thread."""
    logger.info("Initializing async event loop thread...")
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        logger.info("Running async analysis loop...")
        # Schedule background analysis as a task, don't wait for it to complete
        loop.create_task(background_analysis())
        # Keep the loop running forever
        loop.run_forever()
    except KeyboardInterrupt:
        logger.info("Async loop interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error in async loop: {str(e)}", exc_info=True)
    finally:
        logger.info("Closing async loop...")
        loop.close()


if __name__ == "__main__":
    # Load initial config
    try:
        logger.info("=" * 60)
        logger.info("DASHBOARD INITIALIZATION")
        logger.info("=" * 60)
        
        logger.info("Loading configuration...")
        dashboard_state["config"] = load_config()
        logger.info(f"   Exchange: {dashboard_state['config'].exchange_name}")
        logger.info(f"   Pair: {dashboard_state['config'].trading_pair}")
        
        logger.info("Initializing trading bot...")
        dashboard_state["bot"] = TradingBot(dashboard_state["config"])
        
        logger.info("Loading trade history...")
        load_trade_history()
        
        logger.info("Starting async background loop in separate thread...")
        async_thread = threading.Thread(target=run_async_loop, daemon=True)
        async_thread.start()
        logger.info("   [OK] Async thread started")
        
        logger.info("Starting Flask dashboard server...")
        logger.info("   URL: http://localhost:5000")
        logger.info("=" * 60)
        
        logger.info("About to call app.run()...")
        try:
            app.run(debug=False, host="127.0.0.1", port=5000, threaded=True, use_reloader=False)
        except Exception as e:
            logger.error(f"Exception in app.run(): {e}", exc_info=True)
            raise
        
        logger.error("app.run() returned normally - restarting Flask in infinite loop!")
        # Flask exited for some reason - keep restarting it
        while True:
            try:
                logger.info("Flask restart attempt...")
                app.run(debug=False, host="127.0.0.1", port=5000, threaded=True, use_reloader=False)
            except Exception as e:
                logger.error(f"Error in Flask restart: {e}")
                import time
                time.sleep(1)
    except Exception as e:
        logger.error(f"Failed to start dashboard: {str(e)}", exc_info=True)
        raise
