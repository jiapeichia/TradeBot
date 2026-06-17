import time
import pandas as pd
import ccxt

_cache: dict = {}
_cache_ts: dict = {}
CACHE_TTL = 60  # seconds


def _exchange():
    return ccxt.binance({"enableRateLimit": True})


def fetch_ohlcv(pair: str, interval: str = "1h", limit: int = 500) -> pd.DataFrame:
    cache_key = (pair, interval)
    now = time.time()
    if cache_key in _cache and now - _cache_ts[cache_key] < CACHE_TTL:
        return _cache[cache_key]

    ex = _exchange()
    raw = ex.fetch_ohlcv(pair, timeframe=interval, limit=limit)
    df = pd.DataFrame(raw, columns=["timestamp", "open", "high", "low", "close", "volume"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df.set_index("timestamp", inplace=True)
    df = df.astype(float)

    _cache[cache_key] = df
    _cache_ts[cache_key] = now
    return df
