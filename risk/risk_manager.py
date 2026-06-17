import config


class RiskManager:
    def __init__(self, initial_capital: float = config.INITIAL_CAPITAL):
        self.initial_capital = initial_capital
        self.risk_per_trade = config.RISK_PER_TRADE
        self.max_drawdown = config.MAX_DRAWDOWN
        self._halted = False

    def is_halted(self) -> bool:
        return self._halted

    def check_drawdown(self, portfolio_value: float) -> bool:
        """Return True and halt if drawdown limit is breached."""
        drawdown = (self.initial_capital - portfolio_value) / self.initial_capital
        if drawdown >= self.max_drawdown:
            self._halted = True
        return self._halted

    def position_size(self, portfolio_value: float, entry_price: float, stop_loss: float) -> float:
        """Shares/units to buy so that a stop-loss hit costs exactly RISK_PER_TRADE of portfolio."""
        risk_amount = portfolio_value * self.risk_per_trade
        risk_per_unit = entry_price - stop_loss
        if risk_per_unit <= 0:
            return 0.0
        return risk_amount / risk_per_unit

    def stop_loss(self, entry_price: float, atr: float) -> float:
        return entry_price - (atr * 1.5)

    def take_profit(self, entry_price: float, stop_loss: float) -> float:
        risk = entry_price - stop_loss
        return entry_price + (risk * 2)
