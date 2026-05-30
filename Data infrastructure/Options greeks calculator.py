import json
import numpy as np
from scipy.stats import norm

class OptionsGreeksCalculator:
    def __init__(self, S: float, K: float, T: float, r: float, sigma: float):
        """
        Initialize analytical standard European continuous derivatives pricing calculator.
        S: Spot Asset Price
        K: Options Strike Parameter
        T: Time to Expiration Horizon Vector (annualized layout fraction)
        r: Risk-free Interest Yield Threshold Rate
        sigma: Implied Asset Return Volatility Variance Vector
        """
        self.S = float(S)
        self.K = float(K)
        self.T = float(T)
        self.r = float(r)
        self.sigma = float(sigma)
        
        # Guard condition evaluating immediate expiration scenarios
        if self.T <= 0:
            self.d1 = 0.0; self.d2 = 0.0
        else:
            self.d1 = (np.log(self.S / self.K) + (self.r + 0.5 * self.sigma ** 2) * self.T) / (self.sigma * np.sqrt(self.T))
            self.d2 = self.d1 - self.sigma * np.sqrt(self.T)

    def compute_pricing_and_sensitivities(self) -> dict:
        if self.T <= 0:
            return {
                "call_price": max(self.S - self.K, 0.0), "put_price": max(self.K - self.S, 0.0),
                "delta_call": 1.0 if self.S > self.K else 0.0, "delta_put": -1.0 if self.S < self.K else 0.0,
                "gamma": 0.0, "vega": 0.0
            }

        # Black-Scholes pricing core algorithms
        call_price = self.S * norm.cdf(self.d1) - self.K * np.exp(-self.r * self.T) * norm.cdf(self.d2)
        put_price = self.K * np.exp(-self.r * self.T) * norm.cdf(-self.d2) - self.S * norm.cdf(-self.d1)

        # Standard Mathematical Sensitivity Derivatives equations
        gamma = norm.pdf(self.d1) / (self.S * self.sigma * np.sqrt(self.T))
        vega = self.S * norm.pdf(self.d1) * np.sqrt(self.T) / 100.0  # Evaluated per 1% point shift parameter

        delta_call = norm.cdf(self.d1)
        delta_put = delta_call - 1.0

        # Annualized Theta degradation structures
        theta_call = (- (self.S * norm.pdf(self.d1) * self.sigma) / (2 * np.sqrt(self.T)) 
                      - self.r * self.K * np.exp(-self.r * self.T) * norm.cdf(self.d2)) / 252.0
        theta_put = (- (self.S * norm.pdf(self.d1) * self.sigma) / (2 * np.sqrt(self.T)) 
                     + self.r * self.K * np.exp(-self.r * self.T) * norm.cdf(-self.d2)) / 252.0

        return {
            "call_price": round(call_price, 4), "put_price": round(put_price, 4),
            "delta_call": round(delta_call, 4), "delta_put": round(delta_put, 4),
            "gamma": round(gamma, 6), "vega": round(vega, 4),
            "theta_call_daily": round(theta_call, 4), "theta_put_daily": round(theta_put, 4)
        }

if __name__ == "__main__":
    # Test vector execution metrics validation rule script block
    calculator = OptionsGreeksCalculator(S=100.0, K=95.0, T=0.25, r=0.05, sigma=0.20)
    greeks_telemetry = calculator.compute_pricing_and_sensitivities()
    print("Derivatives Telemetry Profile Layout Summary Output Grid Matrix:")
    print(json.dumps(greeks_telemetry, indent=4))