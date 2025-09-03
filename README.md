# Trading Strategies – Streamlit App & Notebook


## Overview

This repository contains:
- A **Streamlit application** to compare simple trading strategies (Buy & Hold, **SMA50, RSI(14), Donchian(20)**) on a chosen stock.
- A **Jupyter Notebook** for exploratory analysis: correlations between stocks, volatility, financial ratios (P/E, EPS, Beta), and a **50-day SMA backtest**.

Market data is primarily fetched via **`yfinance`** (Yahoo Finance).

---

## Repository Structure

- `app.py` — Streamlit application: ticker input, period selection, indicator calculation, cumulative return plots, and **performance table** (Total Return, Annualized Volatility, Sharpe Ratio).
- `Notebook.ipynb` — Analysis notebook **“Statistical analysis of financial data”** with sections:
  1. **Introduction**
  2. **Library imports and parameters**
  3. **Stock data retrieval**
  4. **Stock correlations** (ex. TSLA, MSFT, AMZN)
  5. **Volatility**
  6. **Financial ratios** (*P/E, EPS, Beta*)
  7. **50-day SMA backtest**
- `requirements.txt` — Python dependencies (Streamlit, yfinance, pandas, numpy, matplotlib, seaborn).

> Note: On Linux/WSL, use a **virtual environment** to avoid the PEP 668 “externally-managed environment” error.

---

## Installation (recommended: venv)

```bash
# Clone the repository
git clone https://github.com/PorcherLeo/trading-strategies
cd trading-strategies

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .\.venv\Scripts\activate  # Windows (PowerShell)

# Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you encounter “externally-managed-environment / PEP 668”, create/activate a venv or use Conda.

---

## Run the Streamlit App

```bash
streamlit run app.py
```
Default URL: http://localhost:8501

> On headless environments (SSH/WSL), run:
> ```bash
> streamlit run app.py --server.headless true
> ```

---

## Use the Notebook

Open `Notebook.ipynb` in **JupyterLab**/**VS Code**/**Jupyter Notebook** and execute it cell by cell.  
The notebook covers: price loading, pairwise correlations, volatility metrics, **P/E, EPS, Beta ratios** (when available), and a **50-day SMA backtest**.

---

## Strategies & Metrics (Streamlit app)

**Implemented strategies:**
- **Buy & Hold** : stock’s daily returns.
- **SMA50** : signal = 1 if `Close > SMA(50)`, else 0 ; returns = shifted signal × daily return.
- **RSI(14)** : signal = 1 if RSI<30, -1 if RSI>70 ; returns = shifted signal × daily return.
- **Donchian(20)** : signal = 1 if `Close` breaks the **20-day high** (d-1), -1 if it breaks the **20-day low** (d-1).

**Metrics:**
- **Total Return:** product of (1 + r_j) − 1.
- **Annualized Volatility:** : `std(r_j) × sqrt(252)`.
- **Sharpe Ratio:** : `((mean(r_j) − r_f_j) / std(r_j)) × sqrt(252)` ; `r_f_j` is derived from the annual risk-free rate (user input).

> For safety, the app handles division-by-zero/NaN cases and uses **Adj Close** when available.

---

## Data Sources & Reliability

- Main source: **Yahoo Finance** via `yfinance`.
- If Yahoo errors occur (rate-limit/captcha/network), try **retrying** or **upgrading** `yfinance`.

---

## Quick Troubleshooting

- **`externally-managed-environment` (PEP 668)** → create/activate a **venv**:
  ```bash
  python -m venv .venv && source .venv/bin/activate
  ```
- **`gio: Operation not supported`** on launch → open the URL manually (`http://localhost:8501`) or run in **headless**.
- **`JSONDecodeError` / empty data with `yfinance`** → `pip install -U yfinance` retry, and check proxy/firewall settings.

---

## Roadmap (Future Improvements)

- Interactive parameter sliders for **SMA/RSI/Donchian** windows.
- **Transaction costs** and **slippage modeling** in backtests.
- Additional metrics: **Max Drawdown**, **Calmar/Sortino**, **Hit Ratio**.
- Automatic/fallback **data source selection** (Yahoo/Stooq).
- Export of results and charts in **CSV/PNG** format.

---
