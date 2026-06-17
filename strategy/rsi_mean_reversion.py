import pandas as pd
from .base_strategy import BaseStrategy


class RSIMeanReversion(BaseStrategy):
    def __init__(self, oversold: float = 30.0, overbought: float = 70.0):
        self.oversold = oversold
        self.overbought = overbought

    def generate_signal(self, df: pd.DataFrame) -> str:
        row = df.iloc[-1]
        rsi = row["rsi"]
        close = row["close"]
        ema200 = row["ema200"]

        if pd.isna(rsi) or pd.isna(ema200):
            return "HOLD"

        if rsi < self.oversold and close > ema200:
            return "BUY"
        if rsi > self.overbought:
            return "SELL"
        return "HOLD"
