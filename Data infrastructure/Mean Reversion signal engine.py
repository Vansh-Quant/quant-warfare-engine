import logging
import json
import pandas as pd
import numpy as np
import yfinance as yf

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class MeanReversionSignalEngine:
    def __init__(self, symbol: str, lookback: int = 20, entry_z: float = 2.0, exit_z: float = 0.0):
        self.symbol = symbol
        self.lookback = lookback
        self.entry_z = entry_z
        self.exit_z = exit_z

    def generate_execution_signals(self) -> pd.DataFrame:
        logger.info(f"Building rolling tracking matrix indicators for asset: {self.symbol}")
        df = yf.Ticker(self.symbol).history(period="1y", auto_adjust=True)
        df.columns = [c.lower() for c in df.columns]
        
        # Calculate moving parameters from first principles
        df['rolling_mean'] = df['close'].rolling(window=self.lookback).mean()
        df['rolling_std'] = df['close'].rolling(window=self.lookback).std()
        
        # Derive structural tracking rolling metrics
        df['z_score'] = (df['close'] - df['rolling_mean']) / df['rolling_std']
        df = df.dropna()

        # Signal state tracking vectors: 1=Long, -1=Short, 0=Flat
        signals = np.zeros(len(df))
        current_state = 0 # 0=Flat execution layer, 1=Long layer, -1=Short layer

        # Sequential processing to correctly parse mean reversion threshold states
        for i in range(1, len(df)):
            z = df['z_score'].iloc[i]
            
            if current_state == 0:
                if z <= -self.entry_z:
                    current_state = 1 # Asset oversold -> Trigger Long entry
                elif z >= self.entry_z:
                    current_state = -1 # Asset overbought -> Trigger Short entry
            elif current_state == 1:
                if z >= -self.exit_z:
                    current_state = 0 # Price converged back to tracking mean -> Exit Long
            elif current_state == -1:
                if z <= self.exit_z:
                    current_state = 0 # Price converged back to tracking mean -> Exit Short
                    
            signals[i] = current_state

        df['strategy_state'] = signals
        # Prevent look-ahead tracking errors by shifting vector signals by 1 bar
        df['execution_signal'] = df['strategy_state'].shift(1).fillna(0)
        
        logger.info(f"Signal matrix generated. Active exposure windows logged: {int((df['execution_signal'] != 0).sum())} bars.")
        return df

if __name__ == "__main__":
    engine = MeanReversionSignalEngine("SPY")
    signals_matrix = engine.generate_execution_signals()
    print(signals_matrix[['close', 'z_score', 'execution_signal']].tail(10))