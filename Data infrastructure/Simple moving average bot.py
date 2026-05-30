import logging
import pandas as pd
import numpy as np
import yfinance as yf

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class SMACrossoverBot:
    def __init__(self, fast_period: int = 10, slow_period: int = 30, commission_bps: float = 5.0):
        self.fast = fast_period
        self.slow = slow_period
        self.commission = commission_bps / 10000.0  # Basis points transformation

    def backtest(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info(f"Initializing Vectorized Strategy Array logic setup ({self.fast}/{self.slow} SMA)...")
        work_df = df.copy()

        # Compute simple moving average rolling vectors
        work_df['sma_fast'] = work_df['close'].rolling(window=self.fast).mean()
        work_df['sma_slow'] = work_df['close'].rolling(window=self.slow).mean()

        # Strategy logic step: +1 long configuration, -1 short layout configuration
        work_df['raw_signal'] = np.where(work_df['sma_fast'] > work_df['sma_slow'], 1, -1)

        # CRITICAL VULNERABILITY PREVENTION: Use a 1-bar vector shift 
        # to execute transactions on the NEXT bar open, completely preventing look-ahead bias
        work_df['signal'] = work_df['raw_signal'].shift(1).fillna(0)

        # Strategy Performance Attribution tracking arrays
        work_df['market_returns'] = work_df['close'].pct_change()
        work_df['strategy_returns'] = work_df['signal'] * work_df['market_returns']

        # Evaluate transaction execution cost friction parameters
        work_df['trades'] = work_df['signal'].diff().abs()
        work_df['strategy_returns'] -= work_df['trades'] * self.commission

        work_df['strategy_equity'] = (1 + work_df['strategy_returns'].fillna(0)).cumprod()
        work_df['market_equity'] = (1 + work_df['market_returns'].fillna(0)).cumprod()

        self._evaluate_performance(work_df)
        return work_df

    def _evaluate_performance(self, df: pd.DataFrame):
        strat_ret = (df['strategy_equity'].iloc[-1] - 1) * 100
        mkt_ret = (df['market_equity'].iloc[-1] - 1) * 100
        logger.info(f"Strategy Cumulative Performance: {strat_ret:.2f}% | Benchmark Baseline: {mkt_ret:.2f}%")

if __name__ == "__main__":
    # Ingest data directly via verification pipeline wrapper logic
    ticker_df = yf.Ticker("SPY").history(period="2y", auto_adjust=True)
    ticker_df.columns = [c.lower() for c in ticker_df.columns]
    ticker_df.index = pd.to_datetime(ticker_df.index).tz_localize(None)

    bot = SMACrossoverBot()
    backtest_matrix = bot.backtest(ticker_df)