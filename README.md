# Summer of Science 2026: Algorithmic Trading Backtest

A completed academic project comparing buy and hold with SMA, RSI, MACD, and two hybrid trading rules on RELIANCE, TCS, INFY, and NIFTYBEES. The backtest uses daily Yahoo Finance prices from January 2022 through June 2025.

## Results

The saved results are in [tables/performance_metrics.csv](tables/performance_metrics.csv), with charts in [figures](figures/) and a fuller discussion in [quantitative_findings.md](quantitative_findings.md). No active rule consistently won across the four instruments. For RELIANCE, RSI returned 27.05% versus 37.86% for buy and hold, with a smaller maximum drawdown (-17.75% versus -27.18%). These are historical backtest results, not a live trading record.

![Strategy comparison](figures/Figure_11_7_Performance_Heatmap.png)

## Run

Use Python 3.10 or newer:

```bash
python -m venv .venv
python -m pip install -r requirements.txt
python run_backtest.py
```

The script downloads market data and writes tables and figures relative to the current directory. Yahoo Finance can revise historical prices, and dependency versions can change, so a new run may differ from the saved 2026 results.

## Method

Signals are shifted one trading day before returns are applied. Active strategies pay a 0.1% cost when the position changes. The sample is limited to four Indian instruments and one historical window; it is not an out-of-sample or live validation. The reported Sharpe column is CAGR divided by annualized volatility with a zero risk-free rate.

The [midterm report](reports/Midterm_Report.pdf) and [endterm report](reports/Endterm_Report.pdf) are public copies with the student roll number redacted.


