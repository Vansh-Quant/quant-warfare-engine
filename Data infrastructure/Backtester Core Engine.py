import logging
import json
import pandas as pd
import numpy as np
import yfinance as yf

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class BacktesterCoreEngine:
    def __init__(self, initial_capital: float = 100000.0, commission_bps: float = 5.0, slippage_bps: float = 2.0):
        self.initial_capital = initial_capital
        self.comm = commission_bps / 10000.0
        self.slip = slippage_bps / 10000.0

    def run_event_simulation(self, df: pd.DataFrame, signals_vector: np.ndarray) -> dict:
        logger.info("Initializing event-driven sequential backtest simulator engine...")
        prices = df['close'].to_numpy()
        
        capital = self.initial_capital
        position = 0.0  # Open shares allocation counter
        entry_price = 0.0
        trade_count = 0
        winning_trades = 0
        
        equity_curve = [capital]

        # Process each bar sequentially to mirror real-time structural risk limits
        for i in range(1, len(prices)):
            current_price = prices[i]
            target_signal = signals_vector[i - 1] # Explicit shift execution rule

            # State change evaluation logic: Flat to Long
            if target_signal == 1 and position == 0:
                # Add slippage friction upward on buy order route
                entry_price = current_price * (1 + self.slip)
                shares_to_buy = (capital * 0.95) / entry_price # Use 95% threshold to leave headroom for transaction costs
                transaction_cost = shares_to_buy * entry_price * self.comm
                
                position = shares_to_buy
                capital -= (shares_to_buy * entry_price) + transaction_cost
                trade_count += 1
                logger.info(f"Bar {i}: Executing LONG entry at price {entry_price:.2f}")

            # State change evaluation logic: Long to Exit
            elif target_signal == 0 and position > 0:
                # Add slippage friction downward on sell order route
                exit_price = current_price * (1 - self.slip)
                transaction_cost = position * exit_price * self.comm
                
                gross_proceeds = position * exit_price
                net_pnl = (exit_price - entry_price) * position - (transaction_cost + (position * entry_price * self.comm))
                
                capital += gross_proceeds - transaction_cost
                if net_pnl > 0:
                    winning_trades += 1
                
                position = 0.0
                logger.info(f"Bar {i}: Executing POSITION EXIT at price {exit_price:.2f} | P&L: ${net_pnl:.2f}")

            # Compute dynamic marking to market for equity array logging
            current_equity = capital + (position * current_price)
            equity_curve.append(current_equity)

        equity_series = pd.Series(equity_curve)
        peak = equity_series.cummax()
        drawdowns = (equity_series - peak) / peak

        return {
            "initial_capital": self.initial_capital,
            "final_equity": round(equity_curve[-1], 2),
            "total_trades_executed": trade_count,
            "win_rate_pct": round((winning_trades / trade_count * 100), 2) if trade_count > 0 else 0.0,
            "maximum_peak_to_trough_drawdown_pct": round(float(drawdowns.min() * 100), 2)
        }

if __name__ == "__main__":
    market_df = yf.Ticker("SPY").history(period="1y", auto_adjust=True)
    market_df.columns = [c.lower() for c in market_df.columns]
    
    # Generate mock strategy signal array (toggle long positions every 20 days)
    mock_signals = np.zeros(len(market_df))
    for idx in range(20, len(mock_signals), 40):
        mock_signals[idx:idx+20] = 1

    engine = BacktesterCoreEngine()
    results = engine.run_event_simulation(market_df, mock_signals)
    print(json.dumps(results, indent=4))