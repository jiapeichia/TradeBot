import numpy as np
import pandas as pd
import pytest
from unittest.mock import patch

from research.backtester import Backtester, BacktestResult
from strategy.rsi_mean_reversion import RSIMeanReversion


def make_df(n=400, seed=7):
    np.random.seed(seed)
    close = 30000 + np.cumsum(np.random.randn(n) * 200)
    df = pd.DataFrame(
        {"open": close*0.999, "high": close*1.002, "low": close*0.998,
         "close": close, "volume": np.random.randint(100, 1000, n).astype(float)}
    )
    df.index = pd.date_range("2022-01-01", periods=n, freq="1h")
    return df


def test_backtest_returns_result():
    with patch("research.backtester.fetch_ohlcv", return_value=make_df()):
        bt = Backtester(RSIMeanReversion(), pair="BTCUSDT", interval="1h",
                        start="2022-01-01", end="2022-12-31", initial_capital=100.0)
        result = bt.run()
    assert isinstance(result, BacktestResult)


def test_backtest_summary_no_crash(capsys):
    with patch("research.backtester.fetch_ohlcv", return_value=make_df()):
        bt = Backtester(RSIMeanReversion(), pair="BTCUSDT", interval="1h",
                        start="2022-01-01", end="2022-12-31", initial_capital=100.0)
        result = bt.run()
    result.summary()
    captured = capsys.readouterr()
    assert "BACKTEST" in captured.out or "No trades" in captured.out


def test_empty_result_summary(capsys):
    result = BacktestResult(trades=[], initial_capital=100.0)
    result.summary()
    captured = capsys.readouterr()
    assert "No trades" in captured.out
