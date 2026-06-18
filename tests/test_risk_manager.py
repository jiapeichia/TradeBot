import pytest
from risk.risk_manager import RiskManager


@pytest.fixture
def rm():
    return RiskManager(initial_capital=10000.0)


def test_stop_loss(rm):
    sl = rm.stop_loss(entry_price=30000, atr=200)
    assert sl == pytest.approx(30000 - 200 * 1.5)


def test_take_profit_2to1(rm):
    entry, atr = 30000, 200
    sl = rm.stop_loss(entry, atr)
    tp = rm.take_profit(entry, sl)
    risk = entry - sl
    assert tp == pytest.approx(entry + risk * 2)


def test_position_size(rm):
    # risk_amount = 10000 * 0.02 = 200; risk_per_unit = 300; qty = 200/300
    sl = 30000 - 300
    qty = rm.position_size(portfolio_value=10000, entry_price=30000, stop_loss=sl)
    assert qty == pytest.approx(200 / 300, rel=1e-6)


def test_position_size_zero_when_sl_above_entry(rm):
    assert rm.position_size(10000, 30000, 31000) == 0.0


def test_drawdown_halt(rm):
    assert not rm.is_halted()
    halted = rm.check_drawdown(portfolio_value=8400)  # 16% drawdown > 15%
    assert halted
    assert rm.is_halted()


def test_drawdown_no_halt(rm):
    halted = rm.check_drawdown(portfolio_value=8600)  # 14% drawdown < 15%
    assert not halted
    assert not rm.is_halted()
