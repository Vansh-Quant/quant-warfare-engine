import logging
import json
from datetime import datetime, timezone, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class MarketHoursClock:
    def __init__(self):
        # Configuration setup outlining local market exchange sessions parameters mapping
        self.market_definitions = {
            "NEW_YORK_NYSE": {"tz_offset": -5, "open_hour": 9, "open_min": 30, "close_hour": 16, "close_min": 0},
            "LONDON_LSE": {"tz_offset": 0, "open_hour": 8, "open_min": 0, "close_hour": 16, "close_min": 30},
            "TOKYO_TSE": {"tz_offset": 9, "open_hour": 9, "open_min": 0, "close_hour": 15, "close_min": 0},
            "INDIA_NSE": {"tz_offset": 5.5, "open_hour": 9, "open_min": 15, "close_hour": 15, "close_min": 30}
        }

    def generate_global_status_matrix(self) -> dict:
        logger.info("Computing active global exchange operational tracking states...")
        utc_now = datetime.now(timezone.utc)
        status_matrix = {}

        for market, rules in self.market_definitions.items():
            # Translate absolute UTC vectors into regional local times
            offset_hours = int(rules["tz_offset"])
            offset_minutes = int((rules["tz_offset"] % 1) * 60)
            
            market_time = utc_now + timedelta(hours=offset_hours, minutes=offset_minutes)
            
            # Construct session boundary targets
            open_target = market_time.replace(hour=rules["open_hour"], minute=rules["open_min"], second=0, microsecond=0)
            close_target = market_time.replace(hour=rules["close_hour"], minute=rules["close_min"], second=0, microsecond=0)
            
            is_weekday = market_time.weekday() < 5
            is_active_session = is_weekday and (open_target <= market_time <= close_target)

            status_matrix[market] = {
                "current_local_time": market_time.strftime("%Y-%m-%d %H:%M:%S"),
                "weekday_operational_status": is_weekday,
                "session_active_state": is_active_session,
                "time_to_close_sequence": str(close_target - market_time) if is_active_session else "MARKET_CLOSED"
            }

        return status_matrix

if __name__ == "__main__":
    clock = MarketHoursClock()
    telemetry = clock.generate_global_status_matrix()
    print(json.dumps(telemetry, indent=4))