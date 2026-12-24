import pandas as pd
import yfinance as yf


def fetch_mcx_proxy(interval: str = "15m", period: str = "5d") -> tuple[pd.DataFrame, str]:
    """
    Fetch WTI Crude Oil (CL=F) and USD/INR (INR=X) to approximate MCX Crude Oil (INR/bbl).
    Clearly labeled as a PROXY, not official live MCX feed.
    """
    cl = yf.download("CL=F", interval=interval, period=period, progress=False, auto_adjust=False)
    inr = yf.download("INR=X", interval="1d", period="1mo", progress=False, auto_adjust=False)

    if cl.empty:
        raise ValueError("Could not fetch CL=F data from Yahoo Finance.")

    if isinstance(cl.columns, pd.MultiIndex):
        cl.columns = cl.columns.get_level_values(0)
    if isinstance(inr.columns, pd.MultiIndex):
        inr.columns = inr.columns.get_level_values(0)

    usd_inr = float(inr["Close"].dropna().iloc[-1]) if not inr.empty else 84.0

    df = cl[["Open", "High", "Low", "Close", "Volume"]].copy().dropna()
    for col in ["Open", "High", "Low", "Close"]:
        df[col] = (df[col] * usd_inr).round(2)

    df.index = pd.to_datetime(df.index)
    note = f"PROXY DATA: WTI (CL=F) converted to INR/bbl using USD/INR ≈ {usd_inr:.2f}. Not official MCX feed."
    return df, note


def load_csv_ohlcv(uploaded_file) -> pd.DataFrame:
    df = pd.read_csv(uploaded_file)
    df.columns = [c.strip().title() for c in df.columns]
    required = {"Open", "High", "Low", "Close"}
    if not required.issubset(set(df.columns)):
        raise ValueError(f"CSV must contain columns: {required}. Found: {list(df.columns)}")
    if "Volume" not in df.columns:
        df["Volume"] = 1
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["Open", "High", "Low", "Close"])
    if "Datetime" in df.columns:
        df["Datetime"] = pd.to_datetime(df["Datetime"])
        df = df.set_index("Datetime")
    elif "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"])
        df = df.set_index("Date")
    return df
