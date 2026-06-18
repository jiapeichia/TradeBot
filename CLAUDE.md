# Trade Bot — Architecture & Build Plan

> **Scope:** Crypto-first (BTC/ETH/USDT pairs), paper trading mode built-in, real trading opt-in.
> **Stack:** Python 3.11+, Binance API (or Alpaca for stocks), SQLite for trade logs.

---

## 1. Project Structure

```
tradebot/
├── main.py                  # Entry point — runs the bot loop
├── config.py                # API keys, trading pairs, risk settings
├── data/
│   ├── fetcher.py           # Pull OHLCV candle data from exchange
│   └── indicators.py        # RSI, EMA, MACD, Bollinger Bands (uses TA-Lib)
├── strategy/
│   ├── base_strategy.py     # Abstract base — all strategies inherit this
│   ├── rsi_mean_reversion.py
│   ├── ema_crossover.py
│   └── macd_momentum.py
├── execution/
│   ├── paper_trader.py      # Simulated trades — no real money
│   └── live_trader.py       # Real trades via exchange API
├── risk/
│   └── risk_manager.py      # Position sizing, stop-loss, max drawdown
├── research/
│   └── backtester.py        # Run strategy on historical data
├── logs/
│   └── trade_log.db         # SQLite — every trade recorded
├── tests/                   # pytest test suite (30 tests)
└── dashboard/
    └── report.py            # Print/export performance summary
```

---

## 2. Quick Start

```bash
cp .env.example .env          # fill in API keys (optional for paper mode)
pip install -r requirements.txt
python main.py                # starts paper trading loop
```

### Run the backtester

```python
from research.backtester import Backtester
from strategy.rsi_mean_reversion import RSIMeanReversion

bt = Backtester(
    strategy=RSIMeanReversion(),
    pair="BTCUSDT",
    interval="1h",
    start="2022-01-01",
    end="2024-01-01",
    initial_capital=10.00,
)
bt.run().summary()
```

### View performance report

```python
from dashboard.report import print_summary
print_summary(strategy_name="RSI Mean Reversion", pair="BTCUSDT")
```

### Run tests

```bash
pytest tests/ -v
```

---

## 3. Core Modules

### `config.py`
```python
TRADING_MODE = "paper"          # "paper" or "live"
EXCHANGE = "binance"
PAIRS = ["BTCUSDT", "ETHUSDT"]
RISK_PER_TRADE = 0.02           # 2% of portfolio per trade
MAX_DRAWDOWN = 0.15             # Stop bot if portfolio drops 15%
INITIAL_CAPITAL = 10.00
CANDLE_INTERVAL = "1h"
```

---

### `data/fetcher.py`
- Pulls live OHLCV candles from Binance public API (no key needed for data)
- 60-second in-process cache to avoid hammering the API
- Returns a Pandas DataFrame: `[timestamp, open, high, low, close, volume]`

**Key dependency:** `ccxt` — universal crypto exchange library

---

### `data/indicators.py`
Calculates the following on any OHLCV DataFrame using **TA-Lib**:

| Indicator | Purpose |
|-----------|---------|
| RSI (14) | Overbought / oversold detection |
| EMA 9 / 21 / 200 | Short vs long trend crossover |
| MACD (12,26,9) | Momentum and signal line crossover |
| Bollinger Bands | Volatility range, mean reversion |
| ATR (14) | Average True Range — used for stop-loss sizing |

---

### `strategy/base_strategy.py`
Every strategy must implement:
```python
def generate_signal(self, df: DataFrame) -> str:
    # Returns: "BUY", "SELL", or "HOLD"
```

---

## 4. Strategy Concepts

### Strategy A — RSI Mean Reversion
```
BUY  signal: RSI < 30 AND price above 200 EMA (don't buy in downtrend)
SELL signal: RSI > 70 OR stop-loss hit
```
Best: sideways/ranging markets. Worst: strong trending markets.

### Strategy B — EMA Crossover
```
BUY  signal: EMA9 crosses above EMA21 (golden cross)
SELL signal: EMA9 crosses below EMA21 (death cross)
```
Best: trending markets. Worst: choppy/ranging markets.

### Strategy C — MACD Momentum
```
BUY  signal: MACD line crosses above signal line AND histogram turns positive
SELL signal: MACD line crosses below signal line
```
Best: early trend detection. Worst: low-volatility consolidation.

---

## 5. Risk Manager

```python
# Position sizing — never risk more than RISK_PER_TRADE on one trade
position_size = min(
    (portfolio_value * RISK_PER_TRADE) / (entry_price - stop_loss_price),
    available_capital / entry_price,  # affordability cap
)

# Stop-loss — set automatically using ATR
stop_loss = entry_price - (ATR * 1.5)

# Take-profit — minimum 2:1 reward-to-risk ratio
take_profit = entry_price + (risk_per_unit * 2)

# Max drawdown kill switch — checked against total portfolio value
if portfolio_value < initial_capital * (1 - MAX_DRAWDOWN):
    halt_all_trading()
```

---

## 6. Build Order

1. `config.py` — pairs, mode=paper, capital
2. `data/fetcher.py` — get candle data working first
3. `data/indicators.py` — verify RSI/EMA calculating correctly on real data
4. `strategy/rsi_mean_reversion.py` — one strategy only to start
5. `risk/risk_manager.py` — never skip this step
6. `execution/paper_trader.py` — run it for 2 weeks minimum
7. `research/backtester.py` — validate on historical data
8. `dashboard/report.py` — understand your numbers before going live
9. `execution/live_trader.py` — only after steps 1-8 are solid

**Do not jump to step 9. Ever.**

---

## 7. Dependencies

```
ccxt          # Exchange connectivity
pandas        # Data manipulation
TA-Lib        # Technical indicators (C library — must be installed first)
numpy
sqlalchemy    # Trade log database
python-dotenv # API key management
schedule      # Run bot on interval
rich          # Pretty terminal output
```

> Note: TA-Lib requires the native C library. On Ubuntu: `apt-get install libta-lib-dev`.
> In this environment TA-Lib 0.6.8 is pre-installed.

---

## 8. API Keys — Security Rules

```bash
# .env — NEVER commit this to GitHub
BINANCE_API_KEY=your_key_here
BINANCE_SECRET=your_secret_here

# On Binance when creating API key:
# ✅ Enable: Read, Spot Trading
# ❌ Disable: Withdrawals (never enable this on a bot key)
```

---

## 9. Warnings

| Risk | Reality |
|------|---------|
| Overfitting | A strategy that works on past data often fails live |
| Slippage | Real fills are worse than backtest prices |
| Exchange downtime | Bot must handle API errors gracefully |
| Fees | Binance charges 0.1% per trade — on $10 this matters |
| Liquidity | Small accounts fill easily; scaling up changes execution |

---

*Start by running `python main.py` in paper mode and watching signal output before touching any real money.*
