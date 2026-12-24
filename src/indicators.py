import numpy as np
import pandas as pd


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Compute EMA 9/21/50/200, RSI(14), MACD(12,26,9), and VWAP."""
    out = df.copy()
    close = out["Close"]

    # EMAs
    for span in (9, 21, 50, 200):
        out[f"EMA_{span}"] = close.ewm(span=span, adjust=False).mean()

    # RSI (14)
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    out["RSI_14"] = 100 - (100 / (1 + rs))

    # MACD (12, 26, 9)
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    out["MACD"] = ema12 - ema26
    out["MACD_Signal"] = out["MACD"].ewm(span=9, adjust=False).mean()
    out["MACD_Hist"] = out["MACD"] - out["MACD_Signal"]

    # VWAP (cumulative over dataframe window)
    typical_price = (out["High"] + out["Low"] + out["Close"]) / 3
    vol = out["Volume"].replace(0, np.nan)
    out["VWAP"] = (typical_price * vol).cumsum() / vol.cumsum()

    return out


def compute_fibonacci_levels(df: pd.DataFrame, lookback: int = 100) -> dict:
    window = df.tail(lookback)
    high = float(window["High"].max())
    low = float(window["Low"].min())
    diff = high - low
    return {
        "swing_high": round(high, 2),
        "swing_low": round(low, 2),
        "0.236": round(high - 0.236 * diff, 2),
        "0.382": round(high - 0.382 * diff, 2),
        "0.500": round(high - 0.500 * diff, 2),
        "0.618": round(high - 0.618 * diff, 2),
        "0.786": round(high - 0.786 * diff, 2),
    }


def compute_support_resistance(df: pd.DataFrame, window: int = 50) -> dict:
    recent = df.tail(window)
    pivot = (recent["High"].iloc[-1] + recent["Low"].iloc[-1] + recent["Close"].iloc[-1]) / 3
    return {
        "recent_resistance": round(float(recent["High"].max()), 2),
        "recent_support": round(float(recent["Low"].min()), 2),
        "pivot": round(float(pivot), 2),
    }
