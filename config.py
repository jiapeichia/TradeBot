import os
from dotenv import load_dotenv

load_dotenv()

TRADING_MODE = os.getenv("TRADING_MODE", "paper")   # "paper" or "live"
EXCHANGE = os.getenv("EXCHANGE", "binance")           # "binance" or "alpaca"
PAIRS = ["BTCUSDT", "ETHUSDT"]
RISK_PER_TRADE = 0.02        # 2% of portfolio per trade
MAX_DRAWDOWN = 0.15          # Stop bot if portfolio drops 15%
INITIAL_CAPITAL = 10.00      # Starting capital (USD)
CANDLE_INTERVAL = "1h"       # 1m, 5m, 15m, 1h, 4h, 1d

BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", "")
BINANCE_SECRET = os.getenv("BINANCE_SECRET", "")

DB_PATH = "logs/trade_log.db"
