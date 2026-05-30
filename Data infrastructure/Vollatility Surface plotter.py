import logging
import sys
from datetime import datetime
import pandas as pd
import numpy as np
import yfinance as yf

logger = logging.getLogger(__name__)
class VolatilitySurfacePlotter:
    def __init__(self, symbol: str):
        self.symbol = symbol

    def extract_implied_vol_matrix(self) -> pd.DataFrame:
        logger.info(f"Extracting multi-strike chain data matrices for ticker: {self.symbol}")
        ticker = yf.Ticker(self.symbol)
        
        try:
            expirations = ticker.options
            if not expirations:
                raise ValueError(f"No active derivatives chains found for asset symbol: {self.symbol}")
        except Exception as e:
            logger.error(f"Failed to fetch options chain data: {e}")
            return pd.DataFrame()

        surface_records = []
        today = datetime.now().date() if 'datetime' in sys.modules else pd.Timestamp.now().date()

        # Iterate through the nearest 6 expirations to maintain liquidity density
        for expiry in expirations[:6]:
            try:
                opt_chain = ticker.option_chain(expiry)
                calls_df = opt_chain.calls
                
                expiry_date = pd.to_datetime(expiry).date()
                days_to_maturity = (expiry_date - today).days
                time_to_maturity = days_to_maturity / 365.0
                
                if time_to_maturity <= 0:
                    continue

                for _, row in calls_df.iterrows():
                    # Filter for active contracts with valid implied volatility data
                    if row['impliedVolatility'] > 0.01 and row['volume'] > 5:
                        surface_records.append({
                            "strike": float(row['strike']),
                            "time_to_maturity": float(time_to_maturity),
                            "implied_volatility": float(row['impliedVolatility'])
                        })
            except Exception as chain_err:
                logger.warning(f"Skipping expiry horizon vector {expiry}: {chain_err}")
                continue

        surface_df = pd.DataFrame(surface_records)
        if not surface_df.empty:
            logger.info(f"Surface compilation complete. Extracted {len(surface_df)} valid volatility matrix nodes.")
            return surface_df
        else:
            logger.error("Implied volatility matrix generation failed. Matrix data void.")
            return pd.DataFrame()

if __name__ == "__main__":
    plotter = VolatilitySurfacePlotter("AAPL")
    surface_matrix = plotter.extract_implied_vol_matrix()
    if not surface_matrix.empty:
        print(surface_matrix.head(10).to_string(index=False))