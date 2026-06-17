import pandas as pd
from .base_strategy import BaseStrategy


class EMACrossover(BaseStrategy):
    def generate_signal(self, df: pd.DataFrame) -> str:
        if len(df) < 2:
            return "HOLD"

        prev = df.iloc[-2]
        curr = df.iloc[-1]

        if pd.isna(curr["ema9"]) or pd.isna(curr["ema21"]):
            return "HOLD"

        golden_cross = prev["ema9"] <= prev["ema21"] and curr["ema9"] > curr["ema21"]
        death_cross = prev["ema9"] >= prev["ema21"] and curr["ema9"] < curr["ema21"]

        if golden_cross:
            return "BUY"
        if death_cross:
            return "SELL"
        return "HOLD"
