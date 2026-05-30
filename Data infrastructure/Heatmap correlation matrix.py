import logging
import pandas as pd
import yfinance as yf

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class HeatmapCorrelationMatrix:
    def __init__(self, assets: list = None, period: str = "2y"):
        self.assets = assets or ["SPY", "QQQ", "IWM", "TLT", "GLD", "USO", "BTC-USD"]
        self.period = period

    def construct_correlation_matrix(self) -> pd.DataFrame:
        logger.info("Downloading historical price vectors for correlation evaluation blocks...")
        price_vectors = {}
        
        for symbol in self.assets:
            try:
                df = yf.Ticker(symbol).history(period=self.period, auto_adjust=True)
                df.index = pd.to_datetime(df.index).tz_localize(None)
                price_vectors[symbol] = df['Close']
            except Exception as asset_err:
                logger.error(f"Failed loading data array for {symbol}: {asset_err}")

        # Sync matrix index fields perfectly
        master_df = pd.DataFrame(price_vectors).ffill().dropna()
        returns_df = master_df.pct_change().dropna()
        
        logger.info("Computing Pearson multivariate correlation coefficient structure mapping...")
        correlation_matrix = returns_df.corr(method="pearson")
        
        return correlation_matrix

if __name__ == "__main__":
    matrix_builder = HeatmapCorrelationMatrix()
    corr_results = matrix_builder.construct_correlation_matrix()
    print("\n--- Pearson Inter-Asset Correlation Matrix Grid Summary ---")
    print(corr_results.round(4))