import os
import re
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from dotenv import load_dotenv

from src.prompts import SYSTEM_PROMPT
from src.nvidia_client import DEFAULT_MODELS, run_analysis
from src.indicators import add_indicators, compute_fibonacci_levels, compute_support_resistance
from src.smc import detect_smc
from src.data_loader import fetch_mcx_proxy, load_csv_ohlcv

load_dotenv()

st.set_page_config(
    page_title="MCX Crude Oil — Institutional AI Analyst",
    page_icon="🛢️",
    layout="wide",
)

st.title("🛢️ MCX Crude Oil — Institutional AI Trading Analyst")
st.caption("Powered by NVIDIA NIM AI Models • Technicals + Smart Money Concepts + Macro + Risk Management")

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("⚙️ NVIDIA AI Config")
    default_key = os.getenv("NVIDIA_API_KEY", "")
    api_key = st.text_input("NVIDIA API Key", value=default_key, type="password", help="Get free key at build.nvidia.com")
    model_choice = st.selectbox("NVIDIA Model", DEFAULT_MODELS + ["Custom..."])
    if model_choice == "Custom...":
        model = st.text_input("Custom Model ID", value="meta/llama-3.3-70b-instruct")
    else:
        model = model_choice
    temperature = st.slider("Temperature", 0.0, 1.0, 0.2, 0.05)

    st.divider()
    st.header("🛡️ Risk Calculator (MCX)")
    capital = st.number_input("Trading Capital (INR)", min_value=10000, value=200000, step=10000)
    risk_pct = st.slider("Risk per Trade (%)", 0.25, 5.0, 1.0, 0.25)
    contract_type = st.radio("Contract", ["Crude Oil Mini (10 bbl)", "Crude Oil Regular (100 bbl)"])
    lot_size = 10 if "Mini" in contract_type else 100
    sl_points = st.number_input("Stop Loss (INR points)", min_value=1, value=40, step=5)
    risk_amount = capital * (risk_pct / 100)
    risk_per_lot = sl_points * lot_size
    max_lots = int(risk_amount // risk_per_lot) if risk_per_lot > 0 else 0
    st.metric("Max Risk (INR)", f"₹{risk_amount:,.0f}")
    st.metric("Suggested Lots", f"{max_lots} lot(s)", help=f"Risk per lot: ₹{risk_per_lot:,.0f}")

# ---------------- Data Source ----------------
data_tab1, data_tab2 = st.tabs(["📡 Live Proxy (CL=F × USD/INR)", "📁 Upload Exact MCX CSV"])
df = None
data_note = ""

with data_tab1:
    c1, c2 = st.columns([1, 2])
    with c1:
        tf = st.selectbox("Timeframe", ["15m", "30m", "1h"], index=0)
    with c2:
        period = st.selectbox("Lookback Period", ["5d", "1mo", "2mo"], index=0)
    if st.button("Fetch Latest Market Data", type="primary"):
        with st.spinner("Fetching WTI Crude (CL=F) and USD/INR..."):
            try:
                raw_df, data_note = fetch_mcx_proxy(interval=tf, period=period)
                st.session_state["df"] = raw_df
                st.session_state["data_note"] = data_note
                st.session_state["tf"] = tf
            except Exception as e:
                st.error(f"Data fetch failed: {e}")

with data_tab2:
    uploaded = st.file_uploader("Upload OHLCV CSV (columns: Datetime, Open, High, Low, Close, Volume)", type=["csv"])
    if uploaded is not None:
        try:
            raw_df = load_csv_ohlcv(uploaded)
            st.session_state["df"] = raw_df
            st.session_state["data_note"] = f"USER CSV: {uploaded.name} ({len(raw_df)} candles)"
            st.session_state["tf"] = "Uploaded CSV"
            st.success(f"Loaded {len(raw_df)} candles from {uploaded.name}")
        except Exception as e:
            st.error(f"CSV error: {e}")

df = st.session_state.get("df")
data_note = st.session_state.get("data_note", "")

# ---------------- Chart & Metrics ----------------
if df is not None and len(df) >= 20:
    st.info(data_note)
    df_ind = add_indicators(df)
    fib = compute_fibonacci_levels(df_ind)
    sr = compute_support_resistance(df_ind)
    smc = detect_smc(df_ind)

    last = df_ind.iloc[-1]
    prev = df_ind.iloc[-2]
    chg = float(last["Close"] - prev["Close"])

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Last Price (INR)", f"₹{last['Close']:.2f}", f"{chg:+.2f}")
    m2.metric("RSI (14)", f"{last['RSI_14']:.1f}")
    m3.metric("MACD Hist", f"{last['MACD_Hist']:.2f}")
    m4.metric("VWAP", f"₹{last['VWAP']:.2f}")
    m5.metric("Market Structure", smc["structure"])

    # Plotly Chart
    plot_df = df_ind.tail(120)
    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.06,
        row_heights=[0.72, 0.28],
    )
    fig.add_trace(go.Candlestick(
        x=plot_df.index, open=plot_df["Open"], high=plot_df["High"],
        low=plot_df["Low"], close=plot_df["Close"], name="MCX Crude",
    ), row=1, col=1)
    for col, color in [("EMA_9", "#29b6f6"), ("EMA_21", "#ffa726"), ("EMA_50", "#ab47bc"), ("EMA_200", "#ef5350"), ("VWAP", "#ffffff")]:
        fig.add_trace(go.Scatter(x=plot_df.index, y=plot_df[col], mode="lines", name=col, line=dict(color=color, width=1.2)), row=1, col=1)

    fig.add_trace(go.Scatter(x=plot_df.index, y=plot_df["RSI_14"], mode="lines", name="RSI 14", line=dict(color="#26a69a")), row=2, col=1)
    fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)

    fig.update_layout(height=580, xaxis_rangeslider_visible=False, template="plotly_dark", margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig, use_container_width=True)

    # SMC & Technical Summary
    c_left, c_right = st.columns(2)
    with c_left:
        st.subheader("🧠 Smart Money Concepts (Algorithmic)")
        st.write(f"**Structure:** {smc['structure']}")
        st.write(f"**BOS / CHOCH:** {smc['bos_choch']}")
        st.write(f"**Buy-Side Liquidity (BSL):** ₹{smc['buy_side_liquidity']}")
        st.write(f"**Sell-Side Liquidity (SSL):** ₹{smc['sell_side_liquidity']}")
        st.write("**Recent FVGs:** " + " | ".join(smc["recent_fvgs"]))
        st.write("**Recent Order Blocks:** " + " | ".join(smc["recent_order_blocks"]))
    with c_right:
        st.subheader("📐 Key Levels & Fibonacci")
        st.write(f"**Recent Resistance:** ₹{sr['recent_resistance']} | **Support:** ₹{sr['recent_support']} | **Pivot:** ₹{sr['pivot']}")
        st.write(f"**Fib Swing:** ₹{fib['swing_low']} → ₹{fib['swing_high']}")
        st.write(f"**0.382:** ₹{fib['0.382']} | **0.500:** ₹{fib['0.500']} | **0.618:** ₹{fib['0.618']} | **0.786:** ₹{fib['0.786']}")
else:
    st.warning("Load market data above (Live Proxy or CSV Upload) to view charts and indicators, or run a manual analysis below.")

# ---------------- Fundamental Inputs ----------------
st.divider()
st.subheader("🌍 Macro & Fundamental Context (Optional — leave blank if unknown)")
f1, f2, f3 = st.columns(3)
with f1:
    eia_api = st.text_input("EIA / API Crude Inventory", placeholder="e.g., Draw -3.2M vs -1.5M est")
    opec = st.text_input("OPEC+ Developments", placeholder="e.g., Output cuts extended")
with f2:
    dxy = st.text_input("US Dollar Index (DXY)", placeholder="e.g., 104.2 (Strong/Weak)")
    geo = st.text_input("Geopolitical News", placeholder="e.g., Middle East tensions")
with f3:
    demand_supply = st.text_input("Global Demand & Supply", placeholder="e.g., China stimulus / refinery runs")
    extra_notes = st.text_input("Extra Economic News / Chart Notes", placeholder="e.g., Fed speech tonight")

# ---------------- Run AI Analysis ----------------
st.divider()
if st.button("🚀 Run Institutional AI Analysis (NVIDIA NIM)", type="primary", use_container_width=True):
    if not api_key:
        st.error("Please enter your NVIDIA API Key in the sidebar.")
    else:
        market_summary = "No chart/OHLCV data loaded. Ask for current price or CSV data."
        if df is not None and len(df) >= 20:
            df_ind = add_indicators(df)
            fib = compute_fibonacci_levels(df_ind)
            sr = compute_support_resistance(df_ind)
            smc = detect_smc(df_ind)
            last = df_ind.iloc[-1]
            market_summary = f"""
DATA SOURCE: {data_note}
TIMEFRAME: {st.session_state.get('tf', 'Unknown')}
LAST CLOSE: {last['Close']:.2f} INR/bbl
EMA 9: {last['EMA_9']:.2f} | EMA 21: {last['EMA_21']:.2f} | EMA 50: {last['EMA_50']:.2f} | EMA 200: {last['EMA_200']:.2f}
RSI (14): {last['RSI_14']:.2f}
MACD: {last['MACD']:.2f} | Signal: {last['MACD_Signal']:.2f} | Hist: {last['MACD_Hist']:.2f}
VWAP: {last['VWAP']:.2f}
Support: {sr['recent_support']} | Resistance: {sr['recent_resistance']} | Pivot: {sr['pivot']}
Fibonacci: Low {fib['swing_low']} - High {fib['swing_high']} | 0.382={fib['0.382']}, 0.500={fib['0.500']}, 0.618={fib['0.618']}, 0.786={fib['0.786']}
SMC Structure: {smc['structure']}
BOS/CHOCH: {smc['bos_choch']}
Buy-Side Liquidity: {smc['buy_side_liquidity']} | Sell-Side Liquidity: {smc['sell_side_liquidity']}
FVGs: {smc['recent_fvgs']}
Order Blocks: {smc['recent_order_blocks']}
"""

        user_prompt = f"""Analyze MCX Crude Oil based strictly on the verified data below. Do not fabricate missing data.

=== TECHNICAL & SMC DATA ===
{market_summary}

=== FUNDAMENTAL INPUTS ===
EIA/API Inventory: {eia_api or 'Not provided'}
OPEC+ Decisions: {opec or 'Not provided'}
US Dollar Index (DXY): {dxy or 'Not provided'}
Geopolitical Developments: {geo or 'Not provided'}
Global Demand & Supply: {demand_supply or 'Not provided'}
Relevant Economic News / Notes: {extra_notes or 'Not provided'}

=== RISK PARAMETERS ===
Account Capital: INR {capital:,.0f}
Risk per Trade: {risk_pct}% (INR {risk_amount:,.0f})
Contract: {contract_type} ({lot_size} barrels/lot)
Reference SL Points: {sl_points}
"""
        with st.spinner(f"Analyzing with NVIDIA model ({model})..."):
            try:
                result = run_analysis(api_key, model, SYSTEM_PROMPT, user_prompt, temperature=temperature)
                st.session_state["last_analysis"] = result
            except Exception as e:
                st.error(f"NVIDIA API Error: {e}")

if "last_analysis" in st.session_state:
    analysis = st.session_state["last_analysis"]
    st.subheader("📋 Institutional Analyst Report")

    decision_match = re.search(r"TRADE DECISION:\s*(BUY|SELL|NO TRADE)", analysis, re.IGNORECASE)
    conf_match = re.search(r"CONFIDENCE:\s*(LOW|MEDIUM|HIGH)", analysis, re.IGNORECASE)
    if decision_match:
        d = decision_match.group(1).upper()
        c = conf_match.group(1).upper() if conf_match else "UNKNOWN"
        if d == "BUY":
            st.success(f"🟢 TRADE DECISION: **{d}** | CONFIDENCE: **{c}**")
        elif d == "SELL":
            st.error(f"🔴 TRADE DECISION: **{d}** | CONFIDENCE: **{c}**")
        else:
            st.warning(f"🟡 TRADE DECISION: **{d}** | CONFIDENCE: **{c}**")

    st.markdown(analysis)
    st.download_button(
        "⬇️ Download Analysis (.md)",
        data=analysis,
        file_name="mcx_crude_analysis.md",
        mime="text/markdown",
    )
