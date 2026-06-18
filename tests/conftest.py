import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def ohlcv_df():
    """300-row synthetic 1h OHLCV DataFrame with indicators pre-applied."""
    from data.indicators import add_all

    np.random.seed(42)
    n = 300
    close = 30000 + np.cumsum(np.random.randn(n) * 200)
    df = pd.DataFrame(
        {
            "open": close * 0.999,
            "high": close * 1.002,
            "low": close * 0.998,
            "close": close,
            "volume": np.random.randint(100, 1000, n).astype(float),
        }
    )
    df.index = pd.date_range("2024-01-01", periods=n, freq="1h")
    return add_all(df)
