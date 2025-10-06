import streamlit as st
import pandas as pd
import numpy as np
import requests
from datetime import datetime

# ---------------------------------------------------------
# 🌑 GOD EYE APEX PRO — DARK BLOOMBERG THEME
# ---------------------------------------------------------

st.set_page_config(page_title="God Eye Apex Pro", layout="wide")

# ---------- STYLING ----------
st.markdown("""
<style>
body {
    background-color: #0d1117;
    color: #f0f6fc;
    font-family: 'Inter', sans-serif;
}
.sidebar .sidebar-content {
    background: #161b22;
}
.stButton>button {
    background-color: #238636;
    color: white;
    border-radius: 5px;
    height: 2.5em;
    width: 100%;
}
h1, h2, h3 {
    color: #58a6ff;
}
.metric-card {
    background-color: #161b22;
    padding: 20px;
    border-radius: 10px;
    text-align: center;
    margin: 5px;
}
.metric-label {
    font-size: 0.8rem;
    opacity: 0.7;
}
.metric-value {
    font-size: 1.5rem;
    font-weight: bold;
    color: #f0f6fc;
}
</style>
""", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
st.sidebar.image("https://i.imgur.com/EhA8vHd.png", width=160)
st.sidebar.title("🧿 God Eye Apex Pro")
symbol = st.sidebar.text_input("Enter Symbol (e.g., BTCUSDT, ETHUSDT, AAPL):", "BTCUSDT")
interval = st.sidebar.selectbox("Timeframe", ["1m", "15m", "1h", "4h", "1d"])
source = st.sidebar.selectbox("Data Source", ["Binance", "Bybit"])
st.sidebar.divider()
run_scan = st.sidebar.button("🔍 Run Scan")
run_backtest = st.sidebar.button("📈 Run Backtest")

# ---------- DATA FETCH ----------
def fetch_binance(symbol, interval, limit=500):
    url = "https://api.binance.com/api/v3/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    r = requests.get(url, params=params)
    data = r.json()
    df = pd.DataFrame(data, columns=['t','o','h','l','c','v','ct','qv','n','tb','tq','i'])
    df = df[['t','o','h','l','c','v']]
    df.columns = ['timestamp','open','high','low','close','volume']
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    df[['open','high','low','close','volume']] = df[['open','high','low','close','volume']].astype(float)
    return df

def fetch_bybit(symbol, interval='240', limit=200):
    url = "https://api.bybit.com/v5/market/kline"
    params = {"category": "spot", "symbol": symbol, "interval": interval, "limit": limit}
    r = requests.get(url, params=params)
    data = r.json()
    if data.get("retCode") != 0:
        return None
    df = pd.DataFrame(data["result"]["list"], columns=['t','o','h','l','c','v','_'])
    df = df[['t','o','h','l','c','v']]
    df.columns = ['timestamp','open','high','low','close','volume']
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    df[['open','high','low','close','volume']] = df[['open','high','low','close','volume']].astype(float)
    return df

# ---------- TECH MODULES ----------
def calc_ma(df, n=50):
    return df['close'].rolling(n).mean()

def calc_rsi(df, n=14):
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(n).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(n).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def detect_spring(df):
    low = df['low'].tail(20).min()
    recent_low = df['low'].iloc[-1]
    if recent_low < low * 0.995:
        return True
    return False

# ---------- SCAN LOGIC ----------
def god_eye_scan(df):
    df['MA50'] = calc_ma(df, 50)
    df['RSI'] = calc_rsi(df, 14)
    price = df['close'].iloc[-1]
    ma = df['MA50'].iloc[-1]
    rsi = df['RSI'].iloc[-1]

    score = 0
    if price > ma: score += 0.4
    if 40 < rsi < 60: score += 0.2
    if detect_spring(df): score += 0.4

    status = "READY ✅" if score >= 0.9 else "WATCH 👁️" if score >= 0.8 else "WAIT 🕐"
    return {
        "price": round(price, 2),
        "ma50": round(ma, 2),
        "rsi": round(rsi, 2),
        "alignment": round(score, 2),
        "status": status
    }

# ---------- MAIN ----------
if run_scan:
    with st.spinner("Running God Eye Scan..."):
        df = fetch_binance(symbol, interval) if source == "Binance" else fetch_bybit(symbol)
        if df is not None:
            result = god_eye_scan(df)
            st.markdown(f"## {symbol} — {interval.upper()} Scan Results")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Price", result["price"])
            col2.metric("MA50", result["ma50"])
            col3.metric("RSI", result["rsi"])
            col4.metric("Alignment", f"{result['alignment']*100:.0f}%")
            st.markdown(f"### Signal: **{result['status']}**")
            st.line_chart(df.set_index("timestamp")[["close"]])
        else:
            st.error("⚠️ No data received.")

if run_backtest:
    st.warning("📊 Backtest feature coming soon — under optimization.")
