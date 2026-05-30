import yfinance as yf
import pandas as pd
import os

def fetch_ohlcv(symbol: str, period: str = "2y", interval: str = "1d") -> pd.DataFrame:
    """Fetch OHLCV data with validation and caching.
    
    Args:
        symbol: Ticker (e.g. 'AAPL', 'BTC-USD')
        period:  '1d','5d','1mo','3mo','6mo','1y','2y','5y','10y','ytd','max'
        interval: '1m','2m','5m','15m','30m','60m','90m','1h','1d','5d','1wk','1mo','3mo'
    Returns:
        Clean OHLCV DataFrame with datetime index
    """
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period, interval=interval, auto_adjust=True)
    
    if df.empty:
        raise ValueError(f"No data returned for {symbol}")
    
    # Standardize column names
    df.columns = [c.lower() for c in df.columns]
    df = df[['open', 'high', 'low', 'close', 'volume']]
    
    # Remove weekends and zero-volume rows
    df = df[df['volume'] > 0]
    df.index = pd.to_datetime(df.index).tz_localize(None)  # strip tz
    
    # Forward-fill up to 2 gaps, drop remaining NaN
    df = df.ffill(limit=2).dropna()
    
    print(f"[OK] {symbol}: {len(df)} bars from {df.index[0].date()} to {df.index[-1].date()}")
    return df

# Save to local cache
def save_ohlcv(df: pd.DataFrame, symbol: str, path: str = "./data/") -> None:
    os.makedirs(path, exist_ok=True)
    fp = os.path.join(path, f"{symbol.replace('-','_')}.parquet")
    df.to_parquet(fp, engine="pyarrow", compression="snappy")
    print(f"[OK] Saved {symbol} → {fp}")

if __name__ == "__main__":
    symbols = ["AAPL", "BTC-USD", "GLD", "SPY", "QQQ"]
    for sym in symbols:
        try:
            df = fetch_ohlcv(sym)
            save_ohlcv(df, sym)
            print(df.tail(3))
        except Exception as e:
            print(f"[ERR] {sym}: {e}")