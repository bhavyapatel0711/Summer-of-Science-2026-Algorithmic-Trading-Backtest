# Quantitative Backtesting Results

This section presents the final quantitative backtesting results across four instruments: RELIANCE.NS, TCS.NS, INFY.NS, and NIFTYBEES.NS for the period from January 2022 to June 2025. 

## Dataset Summary

The dataset comprises daily price data for four key instruments, covering both individual equities and a broad market ETF.

**Table 9.1: Dataset Summary**
| Instrument | Start Date | End Date | Total Days |
|---|---|---|---|
| RELIANCE.NS | 2022-01-03 | 2025-06-27 | 861 |
| TCS.NS | 2022-01-03 | 2025-06-27 | 861 |
| INFY.NS | 2022-01-03 | 2025-06-27 | 861 |
| NIFTYBEES.NS | 2022-01-03 | 2025-06-27 | 861 |

## Performance Metrics Comparison

The following table summarizes the key performance indicators (KPIs) for each strategy applied to RELIANCE.NS as a representative equity.

**Table 11.1: Performance Metrics Comparison (RELIANCE.NS)**
| Strategy | Total Return (%) | CAGR (%) | Ann. Volatility (%) | Sharpe Ratio | Max Drawdown (%) | Win Rate (%) |
|---|---|---|---|---|---|---|
| Buy & Hold | 37.86% | 9.85% | 22.61% | 0.44 | -27.18% | 100.0% |
| SMA Crossover | 7.43% | 2.12% | 14.94% | 0.14 | -19.53% | 50.0% |
| RSI | 27.05% | 7.26% | 15.09% | 0.48 | -17.75% | 72.7% |
| MACD | -14.37% | -4.44% | 15.50% | -0.29 | -30.42% | 28.9% |
| Hybrid 1 (SMA+RSI) | 0.72% | 0.21% | 12.38% | 0.02 | -17.05% | 32.0% |
| Hybrid 2 (MACD+BB) | -11.70% | -3.57% | 15.17% | -0.24 | -30.73% | 28.9% |

*Note: Transaction costs (0.1% per trade) and slippage are incorporated in all active strategies.*

![Figure 11.6: Maximum Drawdown Comparison Across Strategies](figures/Figure_11_6_Drawdown_Comparison.png)

![Figure 11.7: Comparative Performance Metrics Across Strategies](figures/Figure_11_7_Performance_Heatmap.png)

## Strategy Comparison Across Instruments

To evaluate robustness, the performance of the strategies was tested across multiple market environments, including a benchmark index ETF (NIFTYBEES.NS) and IT sector stocks (TCS, INFY) which faced a challenging macro environment during this period.

**Table 12.1: Strategy Comparison Across Instruments (Total Return %)**
| Strategy | RELIANCE.NS | TCS.NS | INFY.NS | NIFTYBEES.NS |
|---|---|---|---|---|
| Buy & Hold | 37.86% | -1.00% | -7.16% | 50.84% |
| SMA Crossover | 7.43% | -12.65% | 11.33% | 43.29% |
| RSI | 27.05% | -2.24% | -32.55% | -0.45% |
| MACD | -14.37% | -11.40% | 6.00% | 23.15% |
| Hybrid 1 (SMA+RSI) | 0.72% | -8.39% | 1.35% | 26.25% |
| Hybrid 2 (MACD+BB) | -11.70% | -7.36% | 13.97% | 23.58% |

The results across different instruments indicate that no single strategy consistently outperformed across all market conditions. Certain strategies demonstrated comparatively better performance on trending instruments, whereas others were more resilient during sideways periods. This observation reinforces one of the principal learnings of the project: the effectiveness of technical indicator-based strategies is highly dependent on the underlying market regime and instrument characteristics.

## Final Quantitative Findings Summary

1. **Benchmark Dominance in Uptrends**: During the tested period, NIFTYBEES.NS and RELIANCE.NS exhibited a strong prevailing uptrend. In these strongly trending conditions, the simple **Buy & Hold** approach generally outperformed the active trading strategies in terms of absolute return. This is a common finding, as active strategies often sacrifice some upside to reduce volatility and avoid drawdowns.

2. **Volatility Reduction**: The active strategies successfully reduced portfolio volatility and maximum drawdowns in most cases. For instance, on RELIANCE.NS, the **RSI** strategy achieved a relatively high Sharpe Ratio (0.48 vs 0.44 for Buy & Hold) by keeping volatility low (15.09% vs 22.61%) and reducing the maximum drawdown (-17.75% vs -27.18%), making it a more risk-efficient approach despite lower absolute returns.

3. **Performance in Choppy Markets**: For INFY.NS, which experienced a net decline (-7.16%) over the period, certain active strategies like **SMA Crossover** (11.33%) and **Hybrid 2 (MACD+BB)** (13.97%) were able to extract positive returns by identifying medium-term trends and staying flat during prolonged downturns.

4. **Transaction Cost Impact**: The higher-frequency strategies, particularly MACD and its hybrid variations, executed significantly more trades (approx. 30-40 trades per instrument). The cumulative effect of the 0.1% transaction cost materially dragged down their net performance, underscoring the importance of trading friction in algorithmic systems.

5. **Look-ahead Bias Validation**: The backtesting framework was explicitly engineered to eliminate look-ahead bias by executing trades on day $t$ based on signals generated at the close of day $t-1$. The realistic and often underperforming results of certain indicators (e.g., pure MACD) confirm that the system is not curve-fitted or peeking into future data.

