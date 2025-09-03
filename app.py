import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Analyse Stratégies Financières", layout="wide")

# ---------- Utils ----------
@st.cache_data(show_spinner=False, ttl=3600)
def load_history(ticker: str, period: str = "1y") -> pd.DataFrame:
    try:
        hist = yf.Ticker(ticker).history(period=period, auto_adjust=False)
        # Normalise colonnes attendues
        cols_needed = {"Open","High","Low","Close","Adj Close","Volume"}
        if hist.empty or not cols_needed.issubset(set(hist.columns)):
            return pd.DataFrame()
        # Assure un index propre
        hist = hist.dropna().sort_index()
        return hist
    except Exception:
        return pd.DataFrame()

def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Calcule retours et indicateurs sans muter df d'origine."""
    h = df.copy()

    # Rendements sur Adj Close
    price = h["Adj Close"].astype(float)
    h["Return"] = price.pct_change()

    # --- SMA Strategy (SMA50) ---
    h["SMA50"] = price.rolling(50, min_periods=50).mean()
    h["SMA_Signal"] = (price > h["SMA50"]).astype(int)
    h["SMA_Strategy"] = h["SMA_Signal"].shift(1) * h["Return"]

    # --- RSI(14) ---
    delta = price.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(14, min_periods=14).mean()
    avg_loss = loss.rolling(14, min_periods=14).mean()
    # Évite division par zéro
    rs = avg_gain / avg_loss.replace(0, np.nan)
    h["RSI"] = 100 - (100 / (1 + rs))
    # bornes [0,100]
    h["RSI"] = h["RSI"].clip(0, 100)
    h["RSI_Signal"] = 0
    h.loc[h["RSI"] < 30, "RSI_Signal"] = 1
    h.loc[h["RSI"] > 70, "RSI_Signal"] = -1
    h["RSI_Strategy"] = h["RSI_Signal"].shift(1) * h["Return"]

    # --- Donchian(20) ---
    h["High20"] = h["High"].rolling(20, min_periods=20).max()
    h["Low20"]  = h["Low"].rolling(20,  min_periods=20).min()
    h["Donchian_Signal"] = 0
    h.loc[price > h["High20"].shift(1), "Donchian_Signal"] = 1
    h.loc[price < h["Low20"].shift(1),  "Donchian_Signal"] = -1
    h["Donchian_Strategy"] = h["Donchian_Signal"].shift(1) * h["Return"]

    return h

def performance_table(h: pd.DataFrame, rf_annual: float = 0.02) -> pd.DataFrame:
    rf_daily = rf_annual / 252.0
    strategies = {
        "Buy & Hold": h["Return"],
        "SMA50": h["SMA_Strategy"],
        "RSI": h["RSI_Strategy"],
        "Donchian": h["Donchian_Strategy"],
    }

    rows = []
    for name, ret in strategies.items():
        r = ret.dropna()
        if r.empty:
            rows.append({"Stratégie": name, "Rendement Total (%)": np.nan,
                         "Volatilité (%)": np.nan, "Sharpe Ratio": np.nan})
            continue
        cumulative = (1 + r).prod() - 1
        vol = r.std()
        if vol is None or np.isclose(vol, 0.0, equal_nan=True):
            sharpe = np.nan
            vol_ann = np.nan
        else:
            vol_ann = vol * np.sqrt(252)
            sharpe = ((r.mean() - rf_daily) / vol) * np.sqrt(252)
        rows.append({
            "Stratégie": name,
            "Rendement Total (%)": cumulative * 100,
            "Volatilité (%)": (vol_ann * 100) if not np.isnan(vol_ann) else np.nan,
            "Sharpe Ratio": sharpe,
        })
    df = pd.DataFrame(rows)
    return df

def plot_cumulative(h: pd.DataFrame, ticker: str):
    r_bh  = h["Return"].fillna(0)
    r_sma = h["SMA_Strategy"].fillna(0)
    r_rsi = h["RSI_Strategy"].fillna(0)
    r_don = h["Donchian_Strategy"].fillna(0)

    cum_bh  = (1 + r_bh).cumprod()
    cum_sma = (1 + r_sma).cumprod()
    cum_rsi = (1 + r_rsi).cumprod()
    cum_don = (1 + r_don).cumprod()

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(cum_bh,  label="Buy & Hold")
    ax.plot(cum_sma, label="SMA50")
    ax.plot(cum_rsi, label="RSI")
    ax.plot(cum_don, label="Donchian")
    ax.set_title(f"Comparaison des stratégies – {ticker}")
    ax.set_xlabel("Date")
    ax.set_ylabel("Capital cumulé (base 1.0)")
    ax.legend()
    st.pyplot(fig)

# ---------- UI ----------
st.title("Analyse Stratégies Financières")
st.markdown("Comparez **Buy & Hold** vs **SMA50**, **RSI(14)** et **Donchian(20)**.")

col1, col2, col3 = st.columns([2,1,1])
with col1:
    ticker = st.text_input("Ticker", "TSLA").strip().upper()
with col2:
    period = st.selectbox("Période", ["6mo", "1y", "2y", "5y"], index=1)
with col3:
    rf = st.number_input("Taux sans risque annuel (ex: 0.02 = 2%)",
                         min_value=0.0, max_value=0.2, value=0.02, step=0.005,
                         format="%.4f")

if ticker:
    hist = load_history(ticker, period)
    if hist.empty:
        st.error("Ticker invalide ou données introuvables.")
    else:
        h = compute_indicators(hist)
        st.subheader(f"Analyse pour {ticker}")
        plot_cumulative(h, ticker)

        st.subheader("Performance des stratégies")
        perf_df = performance_table(h, rf_annual=rf)
        st.dataframe(
            perf_df.style.format({
                "Rendement Total (%)": "{:.2f}",
                "Volatilité (%)": "{:.2f}",
                "Sharpe Ratio": "{:.2f}",
            })
        )

        with st.expander("Afficher les données brutes"):
            st.write(h.tail(20))
