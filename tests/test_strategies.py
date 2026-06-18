import numpy as np
import pandas as pd
import pytest

from data.indicators import add_all
from strategy.rsi_mean_reversion import RSIMeanReversion
from strategy.ema_crossover import EMACrossover
from strategy.macd_momentum import MACDMomentum


VALID_SIGNALS = {"BUY", "SELL", "HOLD"}


def test_rsi_signal_valid(ohlcv_df):
    assert RSIMeanReversion().generate_signal(ohlcv_df) in VALID_SIGNALS


def test_ema_signal_valid(ohlcv_df):
    assert EMACrossover().generate_signal(ohlcv_df) in VALID_SIGNALS


def test_macd_signal_valid(ohlcv_df):
    assert MACDMomentum().generate_signal(ohlcv_df) in VALID_SIGNALS


def test_rsi_buy_on_oversold():
    """Force RSI < 30 and price above EMA200 — must return BUY."""
    np.random.seed(1)
    n = 300
    close = 30000 + np.zeros(n)
    df = pd.DataFrame(
        {"open": close, "high": close * 1.001, "low": close * 0.999, "close": close, "volume": np.ones(n) * 500}
    )
    df.index = pd.date_range("2024-01-01", periods=n, freq="1h")
    df = add_all(df)
    # Manually override last row
    df.loc[df.index[-1], "rsi"] = 25.0
    df.loc[df.index[-1], "ema200"] = 29000.0
    assert RSIMeanReversion().generate_signal(df) == "BUY"


def test_rsi_sell_on_overbought():
    np.random.seed(2)
    n = 300
    close = 30000 + np.zeros(n)
    df = pd.DataFrame(
        {"open": close, "high": close * 1.001, "low": close * 0.999, "close": close, "volume": np.ones(n) * 500}
    )
    df.index = pd.date_range("2024-01-01", periods=n, freq="1h")
    df = add_all(df)
    df.loc[df.index[-1], "rsi"] = 75.0
    assert RSIMeanReversion().generate_signal(df) == "SELL"


def test_rsi_hold_on_missing_data():
    df = pd.DataFrame(
        {"open": [1.0], "high": [1.0], "low": [1.0], "close": [1.0], "volume": [1.0]}
    )
    df.index = pd.date_range("2024-01-01", periods=1, freq="1h")
    df = add_all(df)
    assert RSIMeanReversion().generate_signal(df) == "HOLD"


def test_short_df_returns_hold():
    df = pd.DataFrame(
        {"open": [1.0], "high": [1.0], "low": [1.0], "close": [1.0], "volume": [1.0]}
    )
    df.index = pd.date_range("2024-01-01", periods=1, freq="1h")
    df = add_all(df)
    assert EMACrossover().generate_signal(df) == "HOLD"
    assert MACDMomentum().generate_signal(df) == "HOLD"
