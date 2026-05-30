import logging
import json
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import yfinance as yf

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class LinearRegressionPredictor:
    def __init__(self, symbol: str, feature_lags: int = 5):
        self.symbol = symbol
        self.lags = feature_lags
        self.model = LinearRegression()

    def train_and_predict(self) -> dict:
        logger.info(f"Ingesting matrix historical parameters for linear prediction routing: {self.symbol}")
        df = yf.Ticker(self.symbol).history(period="1y", auto_adjust=True)
        df.columns = [c.lower() for c in df.columns]
        
        # Compute historical standard log performance returns vectors
        df['returns'] = np.log(df['close'] / df['close'].shift(1))
        
        # Generate feature matrix maps shifted through trailing lookback horizons
        feature_cols = []
        for lag in range(1, self.lags + 1):
            col_name = f"lag_{lag}"
            df[col_name] = df['returns'].shift(lag)
            feature_cols.append(col_name)
            
        df = df.dropna()

        X = df[feature_cols].to_numpy()
        y = df['returns'].to_numpy()

        # Split data arrays into train/test horizons (80% training window partition boundary)
        split_idx = int(len(df) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        # Fit ordinary least squares linear regression structure
        self.model.fit(X_train, y_train)
        
        # Evaluate model directional out-of-sample execution parameters
        predictions = self.model.predict(X_test)
        direction_accuracy = np.mean(np.sign(predictions) == np.sign(y_test)) * 100

        return {
            "asset_symbol": self.symbol,
            "training_samples_count": len(y_train),
            "testing_samples_count": len(y_test),
            "model_coefficient_slopes": self.model.coef_.tolist(),
            "model_intercept_value": float(self.model.intercept_),
            "out_of_sample_directional_accuracy_pct": round(float(direction_accuracy), 2)
        }

if __name__ == "__main__":
    predictor = LinearRegressionPredictor(symbol="SPY")
    metrics_profile = predictor.train_and_predict()
    print(json.dumps(metrics_profile, indent=4))