.PHONY: run test backtest report

run:
	python main.py

test:
	python -m pytest tests/ -v

backtest:
	python -c "\
from research.backtester import Backtester; \
from strategy.rsi_mean_reversion import RSIMeanReversion; \
Backtester(RSIMeanReversion(), pair='BTCUSDT', interval='1h', \
           start='2022-01-01', end='2024-01-01', initial_capital=10.0).run().summary()"

report:
	python -c "from dashboard.report import print_summary; print_summary()"
