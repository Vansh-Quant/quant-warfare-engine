import logging
import json
import pandas as pd
import numpy as np

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class MonteCarloPriceSimulator:
    def __init__(self, S0: float, mu: float, sigma: float, horizons_days: int = 252, paths_simulated: int = 1000):
        """
        Model asset pricing paths using Geometric Brownian Motion (GBM) dynamics:
        dS = mu * S * dt + sigma * S * dW
        """
        self.S0 = float(S0)
        self.mu = float(mu)
        self.sigma = float(sigma)
        self.N = int(horizons_days)
        self.M = int(paths_simulated)

    def execute_simulation_matrix(self) -> np.ndarray:
        logger.info(f"Initializing Geometric Brownian Motion array parameters (Paths: {self.M}, Horizon: {self.N} Days)")
        dt = 1.0 / 252.0  # Daily scale delta conversion factor
        
        # Pre-allocate complete simulation array layout to maximize compute efficiency
        simulation_matrix = np.zeros((self.N + 1, self.M))
        simulation_matrix[0] = self.S0

        # Generate standard normal distribution array elements for stochastic processes
        for t in range(1, self.N + 1):
            Z = np.random.standard_normal(self.M)
            # Continuous compounding asset path calculation steps
            simulation_matrix[t] = simulation_matrix[t - 1] * np.exp(
                (self.mu - 0.5 * self.sigma ** 2) * dt + self.sigma * np.sqrt(dt) * Z
            )

        final_prices = simulation_matrix[-1]
        logger.info(f"Simulation matrix built. Terminal median price expectation vector: {np.median(final_prices):.2f}")
        return simulation_matrix

if __name__ == "__main__":
    # Test vector properties: S0=150, Drift=10%, Vol=25%, Horizon=60 trading days, 500 paths
    simulator = MonteCarloPriceSimulator(S0=150.0, mu=0.10, sigma=0.25, horizons_days=60, paths_simulated=500)
    paths_matrix = simulator.execute_simulation_matrix()