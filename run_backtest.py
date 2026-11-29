import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import warnings

warnings.filterwarnings('ignore')

# Create output directories
os.makedirs("figures", exist_ok=True)
os.makedirs("tables", exist_ok=True)

# Configuration
SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "NIFTYBEES.NS"]
START_DATE = "2022-01-01"
END_DATE = "2025-06-30"
INITIAL_CAPITAL = 100000.0
TC = 0.001 # Transaction cost 0.1%

# Data fetching
data = {}
for sym in SYMBOLS:
    print(f"Fetching {sym}...")
    df = yf.download(sym, start=START_DATE, end=END_DATE)
    
    # Handle yfinance multi-index columns if present
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # Make sure we have the required columns
    required_cols = ['Close', 'High', 'Low', 'Open', 'Volume']
    for col in required_cols:
        if col not in df.columns and col.title() in df.columns:
            df.rename(columns={col.title(): col}, inplace=True)
            
    df = df.dropna(subset=['Close'])
    data[sym] = df

# Define Indicators
def calc_indicators(df):
    df = df.copy()
    close = df['Close']
    
    # SMA
    df['SMA_20'] = close.rolling(20).mean()
    df['SMA_120'] = close.rolling(120).mean()
    
    # RSI
    delta = close.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI_14'] = 100 - (100 / (1 + rs))
    
    # MACD
    ema_12 = close.ewm(span=12, adjust=False).mean()
    ema_26 = close.ewm(span=26, adjust=False).mean()
    df['MACD'] = ema_12 - ema_26
    df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    
    # Bollinger Bands
    df['BB_Mid'] = close.rolling(20).mean()
    df['BB_Std'] = close.rolling(20).std()
    df['BB_Upper'] = df['BB_Mid'] + 2 * df['BB_Std']
    df['BB_Lower'] = df['BB_Mid'] - 2 * df['BB_Std']
    
    return df

# Backtest function
def backtest(df, signal_col):
    df['Position'] = df[signal_col].shift(1).fillna(0)
    
    df['Market_Return'] = df['Close'].pct_change().fillna(0)
    df['Strategy_Return'] = df['Market_Return'] * df['Position']
    
    df['Pos_Change'] = df['Position'].diff().fillna(0)
    df['Trade_Cost'] = abs(df['Pos_Change']) * TC
    
    df['Net_Return'] = df['Strategy_Return'] - df['Trade_Cost']
    df['Cumulative_Return'] = (1 + df['Net_Return']).cumprod()
    df['Equity'] = INITIAL_CAPITAL * df['Cumulative_Return']
    
    days = len(df)
    total_ret = df['Cumulative_Return'].iloc[-1] - 1
    cagr = (df['Cumulative_Return'].iloc[-1] ** (252 / days)) - 1 if days > 0 else 0
    ann_vol = df['Net_Return'].std() * np.sqrt(252)
    sharpe = (cagr) / ann_vol if ann_vol > 0 else 0 
    
    rolling_max = df['Equity'].cummax()
    drawdown = (df['Equity'] - rolling_max) / rolling_max
    max_dd = drawdown.min()
    
    num_trades = abs(df['Pos_Change']).sum() / 2.0
    
    trades = []
    entry_price = 0
    pos = df['Position'].values
    close = df['Close'].values
    for i in range(1, len(df)):
        if pos[i-1] == 0 and pos[i] == 1:
            entry_price = close[i-1]
        elif pos[i-1] == 1 and pos[i] == 0:
            exit_price = close[i-1]
            if entry_price > 0:
                ret = (exit_price / entry_price) * (1 - TC)**2 - 1
                trades.append(ret)
    if pos[-1] == 1 and entry_price > 0:
        ret = (close[-1] / entry_price) * (1 - TC) - 1
        trades.append(ret)
        
    win_rate = sum(1 for t in trades if t > 0) / len(trades) if len(trades) > 0 else 0
    
    return {
        'Total Return (%)': total_ret * 100,
        'CAGR (%)': cagr * 100,
        'Annualized Volatility (%)': ann_vol * 100,
        'Sharpe Ratio': sharpe,
        'Maximum Drawdown (%)': max_dd * 100,
        'Number of Trades': num_trades,
        'Win Rate (%)': win_rate * 100,
        'Equity': df['Equity'].values,
        'Dates': df.index,
        'Cumulative_Return': df['Cumulative_Return'].values
    }

results = []
equity_curves = {}
dataset_summary = []

for sym in SYMBOLS:
    df = data[sym]
    dataset_summary.append({
        'Instrument': sym,
        'Start Date': df.index[0].strftime('%Y-%m-%d'),
        'End Date': df.index[-1].strftime('%Y-%m-%d'),
        'Total Days': len(df)
    })
    
    df = calc_indicators(df)
    
    df['Sig_SMA'] = np.where(df['SMA_20'] > df['SMA_120'], 1, 0)
    
    sig_rsi = np.zeros(len(df))
    p = 0
    for i in range(len(df)):
        r = df['RSI_14'].iloc[i]
        if pd.isna(r):
            pass
        elif r < 30:
            p = 1
        elif r > 70:
            p = 0
        sig_rsi[i] = p
    df['Sig_RSI'] = sig_rsi
    
    df['Sig_MACD'] = np.where(df['MACD'] > df['MACD_Signal'], 1, 0)
    df['Sig_H1'] = np.where((df['SMA_20'] > df['SMA_120']) & (df['RSI_14'] > 50), 1, 0)
    df['Sig_H2'] = np.where((df['MACD'] > df['MACD_Signal']) & (df['Close'] > df['BB_Lower']), 1, 0)
    df['Sig_BH'] = 1
    
    strats = {
        'Buy & Hold': 'Sig_BH',
        'SMA Crossover': 'Sig_SMA',
        'RSI': 'Sig_RSI',
        'MACD': 'Sig_MACD',
        'Hybrid 1 (SMA+RSI)': 'Sig_H1',
        'Hybrid 2 (MACD+BB)': 'Sig_H2'
    }
    
    equity_curves[sym] = {}
    
    for s_name, s_col in strats.items():
        res = backtest(df.copy(), s_col)
        results.append({
            'Instrument': sym,
            'Strategy': s_name,
            'Total Return (%)': res['Total Return (%)'],
            'CAGR (%)': res['CAGR (%)'],
            'Annualized Volatility (%)': res['Annualized Volatility (%)'],
            'Sharpe Ratio': res['Sharpe Ratio'],
            'Maximum Drawdown (%)': res['Maximum Drawdown (%)'],
            'Number of Trades': res['Number of Trades'],
            'Win Rate (%)': res['Win Rate (%)']
        })
        equity_curves[sym][s_name] = {
            'Dates': res['Dates'],
            'Equity': res['Equity'],
            'CumRet': res['Cumulative_Return']
        }

df_dataset = pd.DataFrame(dataset_summary)
df_dataset.to_csv("tables/dataset_summary.csv", index=False)

df_results = pd.DataFrame(results)
df_results.to_csv("tables/performance_metrics.csv", index=False)

plt.figure(figsize=(10, 6))
plt.plot(equity_curves['RELIANCE.NS']['SMA Crossover']['Dates'], 
         equity_curves['RELIANCE.NS']['SMA Crossover']['Equity'], label='SMA Crossover')
plt.plot(equity_curves['RELIANCE.NS']['Buy & Hold']['Dates'], 
         equity_curves['RELIANCE.NS']['Buy & Hold']['Equity'], label='Buy & Hold', alpha=0.7)
plt.title('Equity Curve: SMA Crossover vs Buy & Hold (RELIANCE.NS)')
plt.ylabel('Equity (INR)')
plt.legend()
plt.grid(True)
plt.savefig("figures/Figure_13_2_Equity_Curve.png", dpi=300)
plt.close()

plt.figure(figsize=(12, 7))
for s_name in strats.keys():
    plt.plot(equity_curves['RELIANCE.NS'][s_name]['Dates'], 
             equity_curves['RELIANCE.NS'][s_name]['CumRet'], label=s_name)
plt.title('Cumulative Return Comparison (RELIANCE.NS)')
plt.ylabel('Cumulative Return')
plt.legend()
plt.grid(True)
plt.savefig("figures/Figure_15_1_Cumulative_Return.png", dpi=300)
plt.close()

for sym in SYMBOLS:
    plt.figure(figsize=(12, 7))
    for s_name in ['SMA Crossover', 'MACD', 'Buy & Hold']:
        plt.plot(equity_curves[sym][s_name]['Dates'], 
                 equity_curves[sym][s_name]['CumRet'], label=s_name)
    plt.title(f'Cumulative Return Comparison ({sym})')
    plt.ylabel('Cumulative Return')
    plt.legend()
    plt.grid(True)
    plt.savefig(f"figures/{sym.replace('.NS', '')}_Cumulative_Return.png", dpi=300)
    plt.close()

# Figure 11.6: Maximum Drawdown Comparison
df_rel = df_results[df_results['Instrument'] == 'RELIANCE.NS'].copy()
plt.figure(figsize=(10, 6))
bars = plt.bar(df_rel['Strategy'], df_rel['Maximum Drawdown (%)'], color='salmon')
plt.title('Figure 11.6: Maximum Drawdown Comparison Across Strategies')
plt.ylabel('Maximum Drawdown (%)')
plt.xticks(rotation=45)
for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval - 1.5, f'{yval:.1f}%', ha='center', va='bottom', color='black', fontweight='bold')
plt.tight_layout()
plt.savefig("figures/Figure_11_6_Drawdown_Comparison.png", dpi=300)
plt.close()

# Figure 11.7: Performance Metrics Heatmap
metrics = ['Total Return (%)', 'CAGR (%)', 'Sharpe Ratio', 'Maximum Drawdown (%)', 'Win Rate (%)']
df_heatmap = df_rel.set_index('Strategy')[metrics].copy()
df_heatmap.index = ['BuyHold', 'SMA', 'RSI', 'MACD', 'Hybrid1', 'Hybrid2']
df_heatmap.columns = ['Return', 'CAGR', 'Sharpe', 'MaxDD', 'WinRate']

fig, ax = plt.subplots(figsize=(8, 6))
cax = ax.matshow(df_heatmap, cmap='RdYlGn')
fig.colorbar(cax)

ax.set_xticks(np.arange(len(df_heatmap.columns)))
ax.set_yticks(np.arange(len(df_heatmap.index)))
ax.set_xticklabels(df_heatmap.columns)
ax.set_yticklabels(df_heatmap.index)
ax.xaxis.set_ticks_position('bottom')

plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")

for i in range(len(df_heatmap.index)):
    for j in range(len(df_heatmap.columns)):
        text = ax.text(j, i, f"{df_heatmap.iloc[i, j]:.2f}",
                       ha="center", va="center", color="black", fontweight='bold')

plt.title('Figure 11.7: Comparative Performance Metrics Across Strategies', pad=20)
plt.tight_layout()
plt.savefig("figures/Figure_11_7_Performance_Heatmap.png", dpi=300)
plt.close()

print("Backtesting complete.")

