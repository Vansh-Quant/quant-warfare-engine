import logging
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class PositionSizingCalculator:
    def __init__(self, account_equity: float, win_probability: float, win_loss_ratio: float):
        """
        Optimize asset weight distributions using the strategic mathematical Kelly Criterion formula:
        f* = (p * b - q) / b
        """
        self.equity = float(account_equity)
        self.p = float(win_probability) # Odds value fraction bounding parameter
        self.b = float(win_loss_ratio)   # Average payout scaling multiplier
        self.q = 1.0 - self.p

    def compute_kelly_fraction(self, fractional_cap_multiplier: float = 0.5) -> dict:
        logger.info("Executing algorithmic variance scaling calculations across Kelly variables...")
        
        # Handle division vulnerabilities across asset data constraints
        if self.b <= 0:
            raise ValueError("Win/Loss payout metric must be strictly greater than zero.")

        # Full Kelly fractional output valuation
        full_kelly_fraction = (self.p * self.b - self.q) / self.b
        
        # Apply strict risk mitigation boundaries (Negative Kelly implies a long-term losing expectation)
        optimal_fraction = max(full_kelly_fraction, 0.0)
        
        # Apply fractional capitalization bounding limits (e.g., Half-Kelly strategy adjustments)
        constrained_fraction = optimal_fraction * fractional_cap_multiplier
        suggested_cash_allocation = self.equity * constrained_fraction

        return {
            "mathematical_edge_detected": full_kelly_fraction > 0,
            "full_kelly_fraction_limit": round(full_kelly_fraction, 4),
            "applied_fractional_kelly_scale": round(constrained_fraction, 4),
            "allocated_capital_limit_usd": round(suggested_cash_allocation, 2),
            "residual_reserve_cash_usd": round(self.equity - suggested_cash_allocation, 2)
        }

if __name__ == "__main__":
    # Test vector input values: $100k account matrix, 55% win rate, 1.2 risk/reward ratio parameter
    calculator = PositionSizingCalculator(account_equity=100000.0, win_probability=0.55, win_loss_ratio=1.2)
    allocation_profile = calculator.compute_kelly_fraction(fractional_cap_multiplier=0.5) # Apply safe Half-Kelly risk bounds
    print(json.dumps(allocation_profile, indent=4))