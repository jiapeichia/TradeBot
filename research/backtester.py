import pandas as pd

from data.fetcher import fetch_ohlcv
from data.indicators import add_all
from risk.risk_manager import RiskManager
from strategy.base_strategy import BaseStrategy
import config


class BacktestResult:
    def __init__(self, trades: list[dict], initial_capital: float):
        self._trades = trades
        self._initial = initial_capital

    def summary(self):
        if not self._trades:
            print("No trades executed.")
            return

        pnls = [t["pnl"] for t in self._trades]
        wins = [p for p in pnls if p > 0]
        losses = [p for p in pnls if p <= 0]
        total_return = sum(pnls)
        final_capital = self._initial + total_return

        equity = self._initial
        peak = equity
        drawdowns = []
        for t in self._trades:
            equity += t["pnl"]
            peak = max(peak, equity)
            drawdowns.append((peak - equity) / peak if peak > 0 else 0)

        max_dd = max(drawdowns) if drawdowns else 0

        returns = pd.Series(pnls) / self._initial
        sharpe = (returns.mean() / returns.std() * (252 ** 0.5)) if returns.std() > 0 else 0

        print("=" * 44)
        print("  TRADEBOT BACKTEST SUMMARY")
        print("=" * 44)
        print(f"  Starting Capital:  ${self._initial:.2f}")
        print(f"  Ending Capital:    ${final_capital:.2f}")
        print(f"  Total Return:      {total_return / self._initial * 100:+.1f}%")
        print(f"  Total Trades:      {len(self._trades)}")
        print(f"  Win Rate:          {len(wins)/len(self._trades)*100:.1f}%")
        print(f"  Avg Win:           ${sum(wins)/len(wins):.2f}" if wins else "  Avg Win:          N/A")
        print(f"  Avg Loss:          ${sum(losses)/len(losses):.2f}" if losses else "  Avg Loss:         N/A")
        print(f"  Max Drawdown:      -{max_dd*100:.1f}%")
        print(f"  Sharpe Ratio:      {sharpe:.2f}")
        print("=" * 44)


class Backtester:
    def __init__(
        self,
        strategy: BaseStrategy,
        pair: str = "BTCUSDT",
        interval: str = "1h",
        start: str = "2022-01-01",
        end: str = "2024-01-01",
        initial_capital: float = config.INITIAL_CAPITAL,
    ):
        self.strategy = strategy
        self.pair = pair
        self.interval = interval
        self.start = pd.Timestamp(start)
        self.end = pd.Timestamp(end)
        self.initial_capital = initial_capital

    def run(self) -> BacktestResult:
        df = fetch_ohlcv(self.pair, self.interval, limit=1000)
        df = add_all(df)
        df = df[(df.index >= self.start) & (df.index < self.end)].dropna()

        capital = self.initial_capital
        risk_mgr = RiskManager(capital)
        position = None
        trades: list[dict] = []

        for i in range(1, len(df)):
            window = df.iloc[: i + 1]
            row = window.iloc[-1]
            signal = self.strategy.generate_signal(window)

            if risk_mgr.check_drawdown(capital):
                break

            if signal == "BUY" and position is None:
                sl = risk_mgr.stop_loss(row["close"], row["atr"])
                tp = risk_mgr.take_profit(row["close"], sl)
                qty = risk_mgr.position_size(capital, row["close"], sl)
                if qty > 0 and row["close"] * qty <= capital:
                    capital -= row["close"] * qty
                    position = {"entry": row["close"], "qty": qty, "sl": sl, "tp": tp}

            elif position is not None:
                exit_price = None
                if signal == "SELL":
                    exit_price = row["close"]
                elif row["close"] <= position["sl"]:
                    exit_price = position["sl"]
                elif row["close"] >= position["tp"]:
                    exit_price = position["tp"]

                if exit_price is not None:
                    pnl = (exit_price - position["entry"]) * position["qty"]
                    capital += exit_price * position["qty"]
                    trades.append({"pnl": pnl, "entry": position["entry"], "exit": exit_price})
                    position = None

        return BacktestResult(trades, self.initial_capital)
