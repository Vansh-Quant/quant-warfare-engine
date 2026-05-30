
"""
Portfolio P&L Tracker
Project #002 — BEGINNER
Tech stack: Python, Pandas, yfinance, Matplotlib

Description: Dynamically tracks open positions, historical drawdowns, 
and geometric returns tracking over multi-asset portfolios.
"""
import os
import sys
import logging
import json
from datetime import datetime
import pandas as pd
import numpy as np

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class PortfolioPLTracker:
    """Core implementation of Portfolio P&L Tracker."""
    
    def __init__(self, config: dict = None):
        # Default allocation weights if none provided
        self.config = config or {
            "assets": {
                "AAPL": 0.30,
                "SPY": 0.40,
                "GLD": 0.15,
                "QQQ": 0.15
            },
            "period": "1y",
            "initial_capital": 100000.0
        }
        self.results = {}
        logger.info("Initialized Portfolio P&L Tracker")
    
    def run(self):
        """Main execution entry point."""
        logger.info("Starting execution...")
        try:
            data = self._load_data()
            processed = self._process(data)
            self.results = self._analyze(processed)
            self._output(processed)
        except Exception as e:
            logger.error(f"Execution failed: {e}")
            raise
    
    def _load_data(self) -> dict:
        """Load data from yfinance for specified portfolio assets."""
        import yfinance as yf
        logger.info("Ingesting asset price data vectors from yfinance API...")
        
        asset_data = {}
        for symbol in self.config["assets"].keys():
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=self.config["period"], auto_adjust=True)
            if df.empty:
                raise ValueError(f"Failed to fetch market data for asset: {symbol}")
            
            # Standardize index and store close prices
            df.index = pd.to_datetime(df.index).tz_localize(None)
            asset_data[symbol] = df['Close']
            logger.info(f"Loaded {len(df)} historical points for {symbol}")
            
        return asset_data
    
    def _process(self, data: dict) -> pd.DataFrame:
        """Align data arrays and compute portfolio returns matrix."""
        logger.info("Processing asset alignment arrays and returns matrix...")
        
        # Combine independent close price series into a single matrix
        price_matrix = pd.DataFrame(data)
        price_matrix = price_matrix.ffill().dropna()
        
        # Calculate daily performance percentage shifts
        returns_matrix = price_matrix.pct_change().dropna()
        
        # Apply static weight matrix parameters
        portfolio_returns = pd.Series(0.0, index=returns_matrix.index)
        for symbol, weight in self.config["assets"].items():
            portfolio_returns += returns_matrix[symbol] * weight
            
        # Build comprehensive simulation log dataframe
        portfolio_df = pd.DataFrame(index=returns_matrix.index)
        portfolio_df['Daily_Return'] = portfolio_returns
        portfolio_df['Cumulative_Return'] = (1 + portfolio_df['Daily_Return']).cumprod()
        portfolio_df['Portfolio_Value'] = portfolio_df['Cumulative_Return'] * self.config["initial_capital"]
        
        # Drawdown profile calculations
        peak_value = portfolio_df['Portfolio_Value'].cummax()
        portfolio_df['Drawdown'] = (portfolio_df['Portfolio_Value'] - peak_value) / peak_value
        
        return portfolio_df
    
    def _analyze(self, df: pd.DataFrame) -> dict:
        """Compute structural risk metrics over the tracking path."""
        logger.info("Computing portfolio telemetry metrics...")
        
        total_return = (df['Portfolio_Value'].iloc[-1] / self.config["initial_capital"]) - 1
        max_drawdown = df['Drawdown'].min()
        
        # Volatility normalization scaled to 252 trading sessions
        daily_vol = df['Daily_Return'].std()
        annual_vol = daily_vol * np.sqrt(252)
        
        # Sharpe metric calculation assuming zero risk-free floor threshold
        sharpe_ratio = (df['Daily_Return'].mean() / daily_vol * np.sqrt(252)) if daily_vol > 0 else 0.0
        
        return {
            "Initial_Capital": self.config["initial_capital"],
            "Final_Value": float(df['Portfolio_Value'].iloc[-1]),
            "Total_Return_Pct": float(total_return * 100),
            "Max_Drawdown_Pct": float(max_drawdown * 100),
            "Annualized_Volatility_Pct": float(annual_vol * 100),
            "Sharpe_Ratio": float(sharpe_ratio),
            "Execution_Timestamp": datetime.now().isoformat()
        }
    
    def _output(self, df: pd.DataFrame):
        """Display raw JSON telemetry outputs to the console."""
        logger.info("Execution complete. Terminal tracking summary:")
        print(json.dumps(self.results, indent=2))


if __name__ == "__main__":
    system = PortfolioPLTracker()
    system.run()