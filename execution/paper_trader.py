import datetime
from dataclasses import dataclass, field
from typing import Optional

from sqlalchemy import create_engine, text
import config
from risk.risk_manager import RiskManager


@dataclass
class Position:
    pair: str
    entry_price: float
    quantity: float
    stop_loss: float
    take_profit: float
    entry_time: datetime.datetime = field(default_factory=datetime.datetime.utcnow)


class PaperTrader:
    def __init__(self, initial_capital: float = config.INITIAL_CAPITAL):
        self.capital = initial_capital
        self.risk_manager = RiskManager(initial_capital)
        self.positions: dict[str, Position] = {}
        self.trades: list[dict] = []

        engine = create_engine(f"sqlite:///{config.DB_PATH}")
        with engine.connect() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pair TEXT,
                    side TEXT,
                    entry_price REAL,
                    exit_price REAL,
                    quantity REAL,
                    pnl REAL,
                    entry_time TEXT,
                    exit_time TEXT,
                    strategy TEXT
                )
            """))
            conn.commit()
        self._engine = engine

    def execute(self, signal: str, pair: str, price: float, atr: float, strategy_name: str = ""):
        if self.risk_manager.check_drawdown(self.portfolio_value()):
            return  # kill switch active

        if signal == "BUY" and pair not in self.positions:
            sl = self.risk_manager.stop_loss(price, atr)
            tp = self.risk_manager.take_profit(price, sl)
            qty = self.risk_manager.position_size(self.capital, price, sl)
            # Cap quantity to what we can actually afford
            affordable = self.capital / price
            qty = min(qty, affordable)
            if qty <= 0:
                return
            self.capital -= price * qty
            self.positions[pair] = Position(pair, price, qty, sl, tp)

        elif signal == "SELL" and pair in self.positions:
            self._close_position(pair, price, strategy_name)

        elif pair in self.positions:
            pos = self.positions[pair]
            if price <= pos.stop_loss or price >= pos.take_profit:
                self._close_position(pair, price, strategy_name)

    def _close_position(self, pair: str, exit_price: float, strategy_name: str):
        pos = self.positions.pop(pair)
        proceeds = exit_price * pos.quantity
        pnl = proceeds - (pos.entry_price * pos.quantity)
        self.capital += proceeds

        trade = {
            "pair": pair,
            "side": "SELL",
            "entry_price": pos.entry_price,
            "exit_price": exit_price,
            "quantity": pos.quantity,
            "pnl": pnl,
            "entry_time": pos.entry_time.isoformat(),
            "exit_time": datetime.datetime.utcnow().isoformat(),
            "strategy": strategy_name,
        }
        self.trades.append(trade)
        self._persist(trade)

    def _persist(self, trade: dict):
        with self._engine.connect() as conn:
            conn.execute(
                text("""
                    INSERT INTO trades (pair,side,entry_price,exit_price,quantity,pnl,entry_time,exit_time,strategy)
                    VALUES (:pair,:side,:entry_price,:exit_price,:quantity,:pnl,:entry_time,:exit_time,:strategy)
                """),
                trade,
            )
            conn.commit()

    def portfolio_value(self) -> float:
        """Cash + open position mark-to-market (entry price approximation)."""
        unrealised = sum(p.entry_price * p.quantity for p in self.positions.values())
        return self.capital + unrealised
