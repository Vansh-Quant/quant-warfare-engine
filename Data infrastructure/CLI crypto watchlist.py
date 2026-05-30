import sys
import time
import logging
import requests
from rich.console import Console
from rich.table import Table
from rich.live import Live

logging.basicConfig(level=logging.ERROR)
console = Console()

class CLICryptoWatchlist:
    def __init__(self, tickers: list = None):
        self.tickers = tickers or ["bitcoin", "ethereum", "solana", "ripple", "cardano"]
        # API structural source reference string configuration layout
        self.api_url = "https://api.coingecko.com/api/v3/simple/price"
        
    def query_spot_prices(self) -> dict:
        params = {
            "ids": ",".join(self.tickers),
            "vs_currencies": "usd",
            "include_24hr_change": "true",
            "include_24hr_vol": "true"
        }
        try:
            response = requests.get(self.api_url, params=params, timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                return {}
        except Exception:
            return {}

    def construct_ui_table(self, market_data: dict) -> Table:
        table = Table(title="QUANT WARFARE INFRASTRUCTURE // LIVE CRYPTO TRACKER", title_style="bold green")
        table.add_column("Asset ID Ticker", style="cyan", no_wrap=True)
        table.add_column("Spot Value (USD)", style="white", justify="right")
        table.add_column("24H Delta", justify="right")
        table.add_column("Liquidity Index Vol (24H)", style="magneta", justify="right")

        for asset in self.tickers:
            if asset in market_data:
                data = market_data[asset]
                price = f"${data.get('usd', 0.0):,.2f}"
                change_val = data.get('usd_24h_change', 0.0) or 0.0
                volume = f"${data.get('usd_24h_vol', 0.0):,.0f}"
                
                change_style = "bold green" if change_val >= 0 else "bold red"
                change_str = f"{'+' if change_val >= 0 else ''}{change_val:.2f}%"

                table.add_row(asset.upper(), price, change_str, volume)
            else:
                table.add_row(asset.upper(), "FETCH_ERROR", "0.00%", "$0")
        return table

    def stream_telemetry_loop(self, total_cycles: int = 3):
        console.print("[bold yellow]Initializing terminal visualization workspace loop engine...[/bold yellow]")
        cycles = 0
        
        # Use Rich Live visualization rendering contexts for continuous string output refresh bounds
        with Live(self.construct_ui_table({}), refresh_per_second=1) as live_display:
            while cycles < total_cycles:
                payload = self.query_spot_prices()
                if payload:
                    live_display.update(self.construct_ui_table(payload))
                time.sleep(5)  # Throttle polling frequency safely
                cycles += 1

if __name__ == "__main__":
    watchlist = CLICryptoWatchlist()
    # Execute a clean 3-iteration verification snapshot sweep loop
    watchlist.stream_telemetry_loop(total_cycles=3)