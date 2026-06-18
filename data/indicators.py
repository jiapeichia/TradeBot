import numpy as np
import pandas as pd
import talib


def add_all(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    c = df["close"].to_numpy(dtype=float)
    h = df["high"].to_numpy(dtype=float)
    lo = df["low"].to_numpy(dtype=float)

    df["rsi"] = talib.RSI(c, timeperiod=14)

    df["ema9"] = talib.EMA(c, timeperiod=9)
    df["ema21"] = talib.EMA(c, timeperiod=21)
    df["ema200"] = talib.EMA(c, timeperiod=200)

    df["macd"], df["macd_signal"], df["macd_hist"] = talib.MACD(
        c, fastperiod=12, slowperiod=26, signalperiod=9
    )

    df["bb_upper"], df["bb_mid"], df["bb_lower"] = talib.BBANDS(
        c, timeperiod=20, nbdevup=2, nbdevdn=2
    )

    df["atr"] = talib.ATR(h, lo, c, timeperiod=14)

    return df
