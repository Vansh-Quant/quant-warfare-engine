import logging
import json
import pandas as pd
import numpy as np
import scipy.stats as stats
import yfinance as yf

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class StatisticalReturnAnalyzer:
    def __init__(self, symbol: str, period: str = "5y"):
        self.symbol = symbol
        self.period = period
        self.metrics = {}

    def execute_analysis_pipeline(self):
        logger.info(f"Ingesting pricing matrix data streams for tracking metrics: {self.symbol}")
        df = yf.Ticker(self.symbol).history(period=self.period, auto_adjust=True)
        if df.empty:
            raise ValueError(f"Null data vector anomaly for asset: {self.symbol}")
            
        df.columns = [c.lower() for c in df.columns]
        
        # Calculate continuously compounded geometric daily logs
        df['log_return'] = np.log(df['close'] / df['close'].shift(1))
        df = df.dropna()

        returns_vector = df['log_return'].to_numpy()
        
        # Calculate higher-order statistical moment distributions
        mean = np.mean(returns_vector)
        variance = np.var(returns_vector)
        skewness = stats.skew(returns_vector)
        kurtosis = stats.kurtosis(returns_vector) # Excess Kurtosis (Normal Distribution = 0)

        # Non-Gaussian fat-tail testing profiles
        jarque_bera_test = stats.jarque_bera(returns_vector)
        
        # Calculate historical Value at Risk (95% confidence threshold level)
        var_95 = np.percentile(returns_vector, 5)

        self.metrics = {
            "symbol": self.symbol,
            "sample_bars": int(len(returns_vector)),
            "mean_returns_daily": float(mean),
            "variance_daily": float(variance),
            "skewness_dimension": float(skewness),
            "excess_kurtosis_dimension": float(kurtosis),
            "jarque_bera_stat": float(jarque_bera_test[0]),
            "jarque_bera_p_value": float(jarque_bera_test[1]),
            "historical_var_95_daily": float(var_95)
        }
        print(json.dumps(self.metrics, indent=4))

if __name__ == "__main__":
    analyzer = StatisticalReturnAnalyzer(symbol="SPY")
    analyzer.execute_analysis_pipeline()