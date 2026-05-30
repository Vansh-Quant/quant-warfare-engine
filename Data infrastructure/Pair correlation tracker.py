import logging
import json
import pandas as pd
import numpy as np
import yfinance as yf

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class PairCorrelationTracker:
    def __init__(self, asset_a: str, asset_b: str, rolling_window: int = 30):
        self.asset_a = asset_a
        self.asset_b = asset_b
        self.window = rolling_window

    def compute_rolling_correlation(self) -> pd.DataFrame:
        logger.info(f"Ingesting historical arrays for pair tracking: {self.asset_a} and {self.asset_b}")
        
        # Load asset data matrices
        df_a = yf.Ticker(self.asset_a).history(period="1y", auto_adjust=True)
        df_b = yf.Ticker(self.asset_b).history(period="1y", auto_adjust=True)
        
        # Align index vectors seamlessly to eliminate data gaps
        df_a.index = pd.to_datetime(df_a.index).tz_localize(None)
        df_b.index = pd.to_datetime(df_b.index).tz_localize(None)

        combined_matrix = pd.DataFrame({
            "a_close": df_a['Close'],
            "b_close": df_b['Close']
        }).ffill().dropna()

        # Derive trailing log return calculation arrays
        combined_matrix['a_ret'] = np.log(combined_matrix['a_close'] / combined_matrix['a_close'].shift(1))
        combined_matrix['b_ret'] = np.log(combined_matrix['b_close'] / combined_matrix['b_close'].shift(1))
        combined_matrix = combined_matrix.dropna()

        # Compute dynamic rolling Pearson coefficient arrays
        combined_matrix['rolling_pearson'] = (
            combined_matrix['a_ret'].rolling(window=self.window)
            .corr(combined_matrix['b_ret'])
        )
        
        logger.info(f"Pair correlation matrix built. Trailing variance node: {combined_matrix['rolling_pearson'].iloc[-1]:.4f}")
        return combined_matrix.dropna()

if __name__ == "__main__":
    # Validate against highly correlated equity index products (SPY vs QQQ)
    tracker = PairCorrelationTracker(asset_a="SPY", asset_b="QQQ")
    pair_matrix = tracker.compute_rolling_correlation()
    print(pair_matrix[['a_close', 'b_close', 'rolling_pearson']].tail(5))