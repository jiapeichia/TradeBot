"""
TradeBot entry point.
Runs the bot loop: fetch data → compute indicators → generate signal → execute.
"""
import time
import schedule
from rich.console import Console

import config
from data.fetcher import fetch_ohlcv
from data.indicators import add_all
from strategy.rsi_mean_reversion import RSIMeanReversion
from execution.paper_trader import PaperTrader
from dashboard.report import print_summary

console = Console()
strategy = RSIMeanReversion()
trader = PaperTrader(initial_capital=config.INITIAL_CAPITAL)


def tick():
    for pair in config.PAIRS:
        try:
            df = fetch_ohlcv(pair, config.CANDLE_INTERVAL)
            df = add_all(df)
            signal = strategy.generate_signal(df)
            price = df["close"].iloc[-1]
            atr = df["atr"].iloc[-1]

            console.print(f"[bold]{pair}[/bold]  price={price:.2f}  signal=[cyan]{signal}[/cyan]")

            if config.TRADING_MODE == "paper":
                trader.execute(signal, pair, price, atr, strategy_name="RSIMeanReversion")
            elif config.TRADING_MODE == "live":
                from execution.live_trader import LiveTrader
                LiveTrader().execute(signal, pair, price, atr, strategy_name="RSIMeanReversion")

        except Exception as exc:
            console.print(f"[red]Error on {pair}: {exc}[/red]")

    if trader.risk_manager.is_halted():
        console.print("[bold red]MAX DRAWDOWN HIT — bot halted.[/bold red]")
        return schedule.CancelJob


if __name__ == "__main__":
    console.print(f"[green]TradeBot starting — mode={config.TRADING_MODE}[/green]")
    tick()  # run immediately on start
    schedule.every().hour.do(tick)
    while True:
        schedule.run_pending()
        time.sleep(30)
