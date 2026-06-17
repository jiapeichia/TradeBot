import datetime
from sqlalchemy import create_engine, text
from rich.console import Console
from rich.table import Table
import config

console = Console()


def print_summary(strategy_name: str = "", pair: str = "", period_start: str = "", period_end: str = ""):
    engine = create_engine(f"sqlite:///{config.DB_PATH}")
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT * FROM trades ORDER BY exit_time")).fetchall()

    if not rows:
        console.print("[yellow]No trades recorded yet.[/yellow]")
        return

    pnls = [r.pnl for r in rows]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p <= 0]
    total_return = sum(pnls)
    final_capital = config.INITIAL_CAPITAL + total_return

    equity = config.INITIAL_CAPITAL
    peak = equity
    drawdowns = []
    for p in pnls:
        equity += p
        peak = max(peak, equity)
        drawdowns.append((peak - equity) / peak if peak > 0 else 0)
    max_dd = max(drawdowns) if drawdowns else 0

    import pandas as pd
    ret_series = pd.Series(pnls) / config.INITIAL_CAPITAL
    sharpe = (ret_series.mean() / ret_series.std() * (252 ** 0.5)) if ret_series.std() > 0 else 0

    console.rule("[bold cyan]TRADEBOT PERFORMANCE SUMMARY[/bold cyan]")
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("", style="dim")
    table.add_column("", style="bold")

    table.add_row("Mode", config.TRADING_MODE.capitalize() + " Trading")
    table.add_row("Pair", pair or ", ".join(config.PAIRS))
    table.add_row("Strategy", strategy_name or "Mixed")
    table.add_row("Period", f"{period_start or '—'} to {period_end or datetime.date.today().isoformat()}")
    table.add_row("", "")
    table.add_row("Starting Capital", f"${config.INITIAL_CAPITAL:.2f}")
    table.add_row("Ending Capital", f"${final_capital:.2f}")
    table.add_row("Total Return", f"{total_return/config.INITIAL_CAPITAL*100:+.1f}%")
    table.add_row("Total Trades", str(len(pnls)))
    table.add_row("Win Rate", f"{len(wins)/len(pnls)*100:.1f}%")
    table.add_row("Avg Win", f"${sum(wins)/len(wins):.2f}" if wins else "N/A")
    table.add_row("Avg Loss", f"${sum(losses)/len(losses):.2f}" if losses else "N/A")
    table.add_row("Max Drawdown", f"-{max_dd*100:.1f}%")
    table.add_row("Sharpe Ratio", f"{sharpe:.2f}")

    console.print(table)
    console.rule()
