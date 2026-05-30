import json
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class RiskRewardCalculator:
    def __init__(self, entry: float, stop_loss: float, take_profit: float, account_equity: float, risk_pct: float = 1.0):
        """
        Evaluate structural fractional transaction configurations prior to order execution routing.
        risk_pct = 1.0 represents risking 1% of total portfolio equity layers.
        """
        self.entry = float(entry)
        self.sl = float(stop_loss)
        self.tp = float(take_profit)
        self.equity = float(account_equity)
        self.risk_fraction = risk_pct / 100.0

    def compute_position_parameters(self) -> dict:
        logger.info("Evaluating transaction risk-fraction optimization metrics...")
        
        # Isolate directional vector properties
        is_long = self.tp > self.entry
        
        risk_per_unit = self.entry - self.sl if is_long else self.sl - self.entry
        reward_per_unit = self.tp - self.entry if is_long else self.entry - self.tp

        if risk_per_unit <= 0 or reward_per_unit <= 0:
            raise ValueError("Structural boundary layout configuration error: check entry, SL, and TP alignments.")

        risk_reward_ratio = reward_per_unit / risk_per_unit
        total_cash_at_risk = self.equity * self.risk_fraction
        
        # Compute exact optimal position unit size constraint variables
        position_units = total_cash_at_risk / risk_per_unit
        notional_value = position_units * self.entry

        return {
            "trade_direction": "LONG" if is_long else "SHORT",
            "unit_risk_exposure": round(risk_per_unit, 2),
            "unit_reward_exposure": round(reward_per_unit, 2),
            "risk_reward_ratio": round(risk_reward_ratio, 2),
            "portfolio_cash_at_risk": round(total_cash_at_risk, 2),
            "optimal_position_units": round(position_units, 4),
            "total_notional_value": round(notional_value, 2),
            "leverage_multiplier_required": round(notional_value / self.equity, 2)
        }

if __name__ == "__main__":
    # Test layout mapping: Buying SPY at 510, Stop Loss at 500, Target at 535
    calculator = RiskRewardCalculator(entry=510.0, stop_loss=500.0, take_profit=535.0, account_equity=100000.0, risk_pct=1.5)
    trade_metrics = calculator.compute_position_parameters()
    print(json.dumps(trade_metrics, indent=4))