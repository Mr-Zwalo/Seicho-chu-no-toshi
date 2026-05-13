"""
Sentiment Analysis Module
Analyzes market sentiment from multiple sources to validate trading signals.
Uses VADER (Twitter sentiment), TextBlob, and optional news API.
"""

from typing import Dict, Tuple, Optional
from datetime import datetime, timedelta
import re
from src.utils.logger import setup_logger

logger = setup_logger("sentiment_analyzer")

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    VADER_AVAILABLE = True
except ImportError:
    VADER_AVAILABLE = False
    logger.warning("VADER sentiment not available - install with: pip install vaderSentiment")

try:
    from textblob import TextBlob
    TEXTBLOB_AVAILABLE = True
except ImportError:
    TEXTBLOB_AVAILABLE = False
    logger.warning("TextBlob not available - install with: pip install textblob")


class SentimentAnalyzer:
    """
    Analyzes market sentiment from multiple sources.
    Can be used to validate Ichimoku signals.
    """

    def __init__(self):
        """Initialize sentiment analyzer."""
        self.vader = SentimentIntensityAnalyzer() if VADER_AVAILABLE else None
        self.sentiment_history = []
        
        logger.info("Sentiment analyzer initialized")
        if not VADER_AVAILABLE:
            logger.warning("VADER disabled - install vaderSentiment for sentiment analysis")

    def analyze_text(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment of given text using multiple methods.

        Args:
            text: Text to analyze (tweets, news, market commentary)

        Returns:
            Dictionary with sentiment scores:
            - vader_compound: -1 (very negative) to +1 (very positive)
            - textblob_polarity: -1 to +1
            - textblob_subjectivity: 0 (objective) to 1 (subjective)
            - overall_sentiment: -1 to +1 (average)
        """
        scores = {}

        # VADER Analysis (optimized for social media)
        if self.vader:
            try:
                vader_scores = self.vader.polarity_scores(text)
                scores["vader_compound"] = vader_scores["compound"]
                scores["vader_positive"] = vader_scores["pos"]
                scores["vader_negative"] = vader_scores["neg"]
                scores["vader_neutral"] = vader_scores["neu"]
            except Exception as e:
                logger.error(f"VADER analysis error: {str(e)}")
                scores["vader_compound"] = 0.0
        else:
            scores["vader_compound"] = 0.0

        # TextBlob Analysis
        if TEXTBLOB_AVAILABLE:
            try:
                blob = TextBlob(text)
                scores["textblob_polarity"] = blob.sentiment.polarity
                scores["textblob_subjectivity"] = blob.sentiment.subjectivity
            except Exception as e:
                logger.error(f"TextBlob analysis error: {str(e)}")
                scores["textblob_polarity"] = 0.0
                scores["textblob_subjectivity"] = 0.0
        else:
            scores["textblob_polarity"] = 0.0
            scores["textblob_subjectivity"] = 0.0

        # Calculate overall sentiment
        scores["overall_sentiment"] = (
            scores.get("vader_compound", 0) * 0.6 + 
            scores.get("textblob_polarity", 0) * 0.4
        )

        return scores

    def analyze_social_media_keyword(self, keyword: str) -> Dict[str, any]:
        """
        Analyze sentiment for a cryptocurrency keyword/symbol.
        
        In real implementation, would fetch from:
        - Twitter API
        - Reddit crypto communities
        - Discord channels
        - Telegram groups
        
        For now, returns mock data structure.

        Args:
            keyword: Crypto symbol (e.g., "BTC", "ETH")

        Returns:
            Dictionary with sentiment metrics
        """
        logger.info(f"Analyzing social sentiment for {keyword}")

        # Mock data structure (would be real API calls in production)
        mock_data = {
            "keyword": keyword,
            "timestamp": datetime.now().isoformat(),
            "sources": {
                "twitter": {
                    "positive_count": 0,
                    "negative_count": 0,
                    "neutral_count": 0,
                    "volume": 0,
                    "sentiment_score": 0.0,
                },
                "reddit": {
                    "positive_count": 0,
                    "negative_count": 0,
                    "neutral_count": 0,
                    "volume": 0,
                    "sentiment_score": 0.0,
                },
            },
            "overall_score": 0.0,
            "bullish_confidence": 0.0,
        }

        return mock_data

    def analyze_market_sentiment(
        self, 
        symbol: str,
        price_data: Optional[dict] = None,
    ) -> Dict[str, any]:
        """
        Analyze overall market sentiment for a symbol.
        
        Combines:
        - Price momentum
        - Volume analysis
        - Social sentiment
        - News sentiment

        Args:
            symbol: Trading pair (e.g., "BTC/USDT")
            price_data: Optional OHLCV price data

        Returns:
            Overall market sentiment analysis
        """
        logger.debug(f"Analyzing market sentiment for {symbol}")

        sentiment = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "components": {
                "price_momentum": self._analyze_price_momentum(price_data),
                "volume_analysis": self._analyze_volume(price_data),
                "social_sentiment": self.analyze_social_media_keyword(symbol.split("/")[0]),
            },
            "overall_sentiment": 0.0,  # Will be calculated
            "sentiment_strength": 0.0,  # 0-100%
            "recommendation": "NEUTRAL",
        }

        # Calculate overall sentiment
        components = sentiment["components"]
        overall = (
            components["price_momentum"].get("score", 0) * 0.4 +
            components["volume_analysis"].get("score", 0) * 0.3 +
            components["social_sentiment"].get("overall_score", 0) * 0.3
        )

        sentiment["overall_sentiment"] = overall
        sentiment["sentiment_strength"] = abs(overall) * 100

        # Determine recommendation
        if overall > 0.5:
            sentiment["recommendation"] = "STRONG_BULLISH"
        elif overall > 0.2:
            sentiment["recommendation"] = "BULLISH"
        elif overall < -0.5:
            sentiment["recommendation"] = "STRONG_BEARISH"
        elif overall < -0.2:
            sentiment["recommendation"] = "BEARISH"
        else:
            sentiment["recommendation"] = "NEUTRAL"

        return sentiment

    @staticmethod
    def _analyze_price_momentum(price_data: Optional[dict]) -> Dict[str, float]:
        """Analyze price momentum from OHLCV data."""
        if not price_data:
            return {"score": 0.0, "description": "No price data"}

        try:
            closes = price_data.get("Close", [])
            if len(closes) < 2:
                return {"score": 0.0, "description": "Insufficient data"}

            # Simple momentum: recent vs average
            recent = closes[-1]
            avg = sum(closes[-10:]) / min(10, len(closes))
            
            momentum = (recent - avg) / avg if avg != 0 else 0
            momentum = max(-1, min(1, momentum * 10))  # Normalize to -1 to 1

            return {"score": momentum, "description": "Price momentum"}
        except Exception as e:
            logger.error(f"Price momentum analysis error: {str(e)}")
            return {"score": 0.0, "description": "Error analyzing momentum"}

    @staticmethod
    def _analyze_volume(price_data: Optional[dict]) -> Dict[str, float]:
        """Analyze volume trends."""
        if not price_data:
            return {"score": 0.0, "description": "No volume data"}

        try:
            volumes = price_data.get("Volume", [])
            if len(volumes) < 2:
                return {"score": 0.0, "description": "Insufficient data"}

            # Recent volume vs average volume
            recent_vol = volumes[-1]
            avg_vol = sum(volumes[-10:]) / min(10, len(volumes))
            
            vol_ratio = recent_vol / avg_vol if avg_vol > 0 else 1
            vol_score = (vol_ratio - 1) * 0.5  # Normalize
            vol_score = max(-1, min(1, vol_score))

            return {"score": vol_score, "description": "Volume analysis"}
        except Exception as e:
            logger.error(f"Volume analysis error: {str(e)}")
            return {"score": 0.0, "description": "Error analyzing volume"}

    def validate_signal_with_sentiment(
        self,
        ichimoku_signal: str,
        ichimoku_strength: float,
        sentiment_score: float,
    ) -> Dict[str, any]:
        """
        Validate Ichimoku signal using sentiment analysis.
        
        Stronger signals when sentiment agrees with Ichimoku.

        Args:
            ichimoku_signal: Signal from Ichimoku (STRONG_BUY, BUY, etc.)
            ichimoku_strength: Signal strength (0-100%)
            sentiment_score: Sentiment analysis score (-1 to +1)

        Returns:
            Validated signal with confidence boost/penalty
        """
        logger.debug(f"Validating signal: {ichimoku_signal} (strength: {ichimoku_strength:.0f}%)")

        validation = {
            "original_signal": ichimoku_signal,
            "original_strength": ichimoku_strength,
            "sentiment_alignment": "NONE",
            "alignment_score": 0.0,
            "confidence_boost": 0.0,
            "final_signal": ichimoku_signal,
            "final_strength": ichimoku_strength,
            "recommendation": ichimoku_signal,
        }

        # Check if sentiment aligns with signal
        is_bullish = "BUY" in ichimoku_signal
        is_bearish = "SELL" in ichimoku_signal

        if is_bullish and sentiment_score > 0.2:
            validation["sentiment_alignment"] = "ALIGNED"
            validation["alignment_score"] = sentiment_score
            validation["confidence_boost"] = min(20, sentiment_score * 20)
        elif is_bearish and sentiment_score < -0.2:
            validation["sentiment_alignment"] = "ALIGNED"
            validation["alignment_score"] = abs(sentiment_score)
            validation["confidence_boost"] = min(20, abs(sentiment_score) * 20)
        elif (is_bullish and sentiment_score < -0.2) or (is_bearish and sentiment_score > 0.2):
            validation["sentiment_alignment"] = "CONFLICTED"
            validation["alignment_score"] = abs(sentiment_score)
            validation["confidence_boost"] = -10  # Reduce confidence
        else:
            validation["sentiment_alignment"] = "NEUTRAL"
            validation["alignment_score"] = 0.0
            validation["confidence_boost"] = 0.0

        # Calculate final strength
        final_strength = ichimoku_strength + validation["confidence_boost"]
        final_strength = max(0, min(100, final_strength))

        validation["final_strength"] = final_strength
        validation["final_signal"] = ichimoku_signal  # Signal doesn't change, just confidence
        validation["recommendation"] = ichimoku_signal

        logger.debug(
            f"Signal validation: {ichimoku_signal} "
            f"({ichimoku_strength:.0f}%) → ({final_strength:.0f}%) - "
            f"{validation['sentiment_alignment']}"
        )

        return validation

    def get_sentiment_summary(self) -> Dict[str, any]:
        """Get summary of recent sentiment analysis."""
        if not self.sentiment_history:
            return {
                "status": "No sentiment data yet",
                "history_length": 0,
            }

        recent = self.sentiment_history[-10:]
        avg_sentiment = sum(s.get("overall_sentiment", 0) for s in recent) / len(recent)

        return {
            "recent_sentiment": avg_sentiment,
            "sentiment_trend": "IMPROVING" if avg_sentiment > 0 else "DECLINING",
            "history_length": len(self.sentiment_history),
            "last_update": self.sentiment_history[-1].get("timestamp"),
        }
