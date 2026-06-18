import os
import pytest
from execution.paper_trader import PaperTrader


DB = "logs/test_paper.db"


@pytest.fixture(autouse=True)
def clean_db():
    yield
    if os.path.exists(DB):
        os.remove(DB)


@pytest.fixture
def trader(monkeypatch, tmp_path):
    monkeypatch.setattr("config.DB_PATH", DB)
    os.makedirs("logs", exist_ok=True)
    return PaperTrader(initial_capital=100.0)


def test_buy_opens_position(trader):
    trader.execute("BUY", "BTCUSDT", 30000, 200)
    assert "BTCUSDT" in trader.positions


def test_sell_closes_position(trader):
    trader.execute("BUY", "BTCUSDT", 30000, 200)
    trader.execute("SELL", "BTCUSDT", 30600, 200)
    assert "BTCUSDT" not in trader.positions
    assert len(trader.trades) == 1


def test_profitable_trade(trader):
    trader.execute("BUY", "BTCUSDT", 30000, 200)
    before = trader.portfolio_value()
    trader.execute("SELL", "BTCUSDT", 31000, 200)
    assert trader.trades[0]["pnl"] > 0


def test_stop_loss_auto_close(trader):
    trader.execute("BUY", "BTCUSDT", 30000, 200)
    pos = trader.positions["BTCUSDT"]
    # Feed a price below stop-loss
    trader.execute("HOLD", "BTCUSDT", pos.stop_loss - 1, 200)
    assert "BTCUSDT" not in trader.positions


def test_take_profit_auto_close(trader):
    trader.execute("BUY", "BTCUSDT", 30000, 200)
    pos = trader.positions["BTCUSDT"]
    trader.execute("HOLD", "BTCUSDT", pos.take_profit + 1, 200)
    assert "BTCUSDT" not in trader.positions


def test_no_double_buy(trader):
    trader.execute("BUY", "BTCUSDT", 30000, 200)
    trader.execute("BUY", "BTCUSDT", 30000, 200)
    assert len(trader.positions) == 1


def test_kill_switch_halts_trading(trader):
    trader.risk_manager._halted = True
    trader.execute("BUY", "BTCUSDT", 30000, 200)
    assert "BTCUSDT" not in trader.positions


def test_portfolio_value_includes_open_position(trader):
    trader.execute("BUY", "BTCUSDT", 30000, 200)
    pv = trader.portfolio_value()
    assert pv > 0


def test_trade_recorded_in_db(trader):
    from sqlalchemy import create_engine, text
    trader.execute("BUY", "BTCUSDT", 30000, 200, "test_strategy")
    trader.execute("SELL", "BTCUSDT", 30600, 200, "test_strategy")
    engine = create_engine(f"sqlite:///{DB}")
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT * FROM trades")).fetchall()
    assert len(rows) == 1
    assert rows[0].strategy == "test_strategy"
