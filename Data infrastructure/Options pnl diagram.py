import logging
import json
import numpy as np

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class OptionsPnLDiagram:
    def __init__(self, strike: float, premium: float, position_type: str = "long", option_type: str = "call"):
        self.K = float(strike)
        self.premium = float(premium)
        self.position = position_type.lower() # long or short
        self.option = option_type.lower()     # call or put

    def generate_payoff_profile(self, spot_range_pct: float = 0.20) -> dict:
        logger.info(f"Generating terminal structural payoff grids for strategy: {self.position} {self.option}")
        
        # Build an underlying asset price grid array boundaries around strike matrix
        low_bound = self.K * (1.0 - spot_range_pct)
        high_bound = self.K * (1.0 + spot_range_pct)
        spot_axis = np.linspace(low_bound, high_bound, 11)
        
        payoff_profile = []

        for spot in spot_axis:
            # Evaluate baseline execution payout value from first principles
            if self.option == "call":
                intrinsic_val = max(spot - self.K, 0.0)
            else:
                intrinsic_val = max(self.K - spot, 0.0)
                
            # Factor in premium allocation variables across directional boundaries
            if self.position == "long":
                net_pnl = intrinsic_val - self.premium
            else:
                net_pnl = self.premium - intrinsic_val
                
            payoff_profile.append({
                "underlying_spot": round(float(spot), 2),
                "net_pnl_output": round(float(net_pnl), 2)
            })

        # Calculate exact capital break-even boundaries
        break_even = self.K + self.premium if self.option == "call" else self.K - self.premium

        return {
            "strategy_configuration": f"{self.position.upper()}_{self.option.upper()}",
            "break_even_boundary": round(break_even, 2),
            "payoff_matrix_grid": payoff_profile
        }

if __name__ == "__main__":
    # Test vector: $100 Long Call option layout with $5 premium allocation
    generator = OptionsPnLDiagram(strike=100.0, premium=5.0, position_type="long", option_type="call")
    pnl_telemetry = generator.generate_payoff_profile()
    print(json.dumps(pnl_telemetry, indent=4))