import logging
import pandas as pd
import yfinance as yf

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class CandlestickPatternDetector:
    def __init__(self, symbol: str):
        self.symbol = symbol

    def parse_market_formations(self) -> pd.DataFrame:
        logger.info(f"Querying matrix layers for structural pattern profiling: {self.symbol}")
        df = yf.Ticker(self.symbol).history(period="1y", auto_adjust=True)
        df.columns = [c.lower() for c in df.columns]
        
        # Calculate raw matrix bounds for signature scanning logic from first principles
        df['body_size'] = (df['close'] - df['open']).abs()
        df['total_range'] = df['high'] - df['low']
        df['avg_range'] = df['total_range'].rolling(20).mean()
        
        # 1. Doji Signature scanning rule profile setup
        df['pattern_doji'] = (df['close'] - df['open']).abs() <= (df['total_range'] * 0.1)
        
        # 2. Hammer / Hanging Man signature scanning logic matrix bounds
        df['bullish_hammer'] = (
            (df['close'] > df['open']) & 
            ((df['open'] - df['low']) >= (df['body_size'] * 2)) & 
            ((df['high'] - df['close']) <= (df['body_size'] * 0.5)) &
            (df['total_range'] > (df['avg_range'] * 0.7))
        )
        
        # 3. Bearish Engulfing structural boundary pattern matching tracking
        df['bearish_engulfing'] = (
            (df['close'].shift(1) > df['open'].shift(1)) & # Prior bar was bullish
            (df['close'] < df['open']) &                  # Current bar is bearish
            (df['open'] >= df['close'].shift(1)) &        # Current open engulfs prior close
            (df['close'] <= df['open'].shift(1))          # Current close engulfs prior open
        )

        detected_events = df[df['pattern_doji'] | df['bullish_hammer'] | df['bearish_engulfing']]
        logger.info(f"Scan complete. Isolated {len(detected_events)} matching profile layout structural events.")
        return detected_events[['open', 'high', 'low', 'close', 'pattern_doji', 'bullish_hammer', 'bearish_engulfing']]

if __name__ == "__main__":
    detector = CandlestickPatternDetector(symbol="AAPL")
    matches = detector.parse_market_formations()
    print("\n--- Sample Anomalies & Signatures Matrix Match Output View ---")
    print(matches.tail(5))