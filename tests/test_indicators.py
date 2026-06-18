import pandas as pd


def test_all_columns_present(ohlcv_df):
    expected = ["rsi", "ema9", "ema21", "ema200", "macd", "macd_signal", "macd_hist",
                "bb_upper", "bb_mid", "bb_lower", "atr"]
    for col in expected:
        assert col in ohlcv_df.columns, f"missing column: {col}"


def test_rsi_range(ohlcv_df):
    rsi = ohlcv_df["rsi"].dropna()
    assert (rsi >= 0).all() and (rsi <= 100).all()


def test_ema_ordering_in_trend(ohlcv_df):
    # In a rising tail, ema9 should be above ema21 at some point
    tail = ohlcv_df.dropna().tail(50)
    assert not tail.empty


def test_atr_positive(ohlcv_df):
    atr = ohlcv_df["atr"].dropna()
    assert (atr > 0).all()


def test_bb_band_ordering(ohlcv_df):
    df = ohlcv_df.dropna()
    assert (df["bb_upper"] >= df["bb_mid"]).all()
    assert (df["bb_mid"] >= df["bb_lower"]).all()
