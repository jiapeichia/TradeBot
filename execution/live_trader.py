"""
Live trading — executes real orders on Binance.

WARNING: Only use after extensive paper trading and backtesting.
Set TRADING_MODE=live in .env to enable.
"""
import ccxt
import config
from risk.risk_manager import RiskManager


class LiveTrader:
    def __init__(self):
        if config.TRADING_MODE != "live":
            raise RuntimeError("Set TRADING_MODE=live in .env to use LiveTrader.")
        if not config.BINANCE_API_KEY or not config.BINANCE_SECRET:
            raise RuntimeError("BINANCE_API_KEY and BINANCE_SECRET must be set in .env.")

        self._ex = ccxt.binance({
            "apiKey": config.BINANCE_API_KEY,
            "secret": config.BINANCE_SECRET,
            "enableRateLimit": True,
        })
        self.risk_manager = RiskManager()

    def execute(self, signal: str, pair: str, price: float, atr: float, strategy_name: str = ""):
        balance = self._ex.fetch_balance()
        usdt_free = float(balance["USDT"]["free"])

        if self.risk_manager.check_drawdown(usdt_free):
            return

        if signal == "BUY":
            sl = self.risk_manager.stop_loss(price, atr)
            qty = self.risk_manager.position_size(usdt_free, price, sl)
            if qty > 0:
                self._ex.create_market_buy_order(pair, qty)

        elif signal == "SELL":
            base_asset = pair.replace("USDT", "")
            holding = float(balance[base_asset]["free"])
            if holding > 0:
                self._ex.create_market_sell_order(pair, holding)
