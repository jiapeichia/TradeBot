import pandas as pd
from .base_strategy import BaseStrategy


class MACDMomentum(BaseStrategy):
    def generate_signal(self, df: pd.DataFrame) -> str:
        if len(df) < 2:
            return "HOLD"

        prev = df.iloc[-2]
        curr = df.iloc[-1]

        if pd.isna(curr["macd"]) or pd.isna(curr["macd_signal"]):
            return "HOLD"

        bull_cross = (
            prev["macd"] <= prev["macd_signal"]
            and curr["macd"] > curr["macd_signal"]
            and curr["macd_hist"] > 0
        )
        bear_cross = (
            prev["macd"] >= prev["macd_signal"]
            and curr["macd"] < curr["macd_signal"]
        )

        if bull_cross:
            return "BUY"
        if bear_cross:
            return "SELL"
        return "HOLD"
