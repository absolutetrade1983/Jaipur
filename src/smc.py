import pandas as pd


def detect_smc(df: pd.DataFrame, swing_window: int = 5) -> dict:
    """Basic algorithmic detection of Swings, BOS/CHOCH, FVGs, Liquidity & Order Blocks."""
    data = df.copy().reset_index(drop=True)
    highs = data["High"].values
    lows = data["Low"].values
    closes = data["Close"].values
    opens = data["Open"].values
    n = len(data)

    swing_highs = []
    swing_lows = []
    for i in range(swing_window, n - swing_window):
        if highs[i] == max(highs[i - swing_window : i + swing_window + 1]):
            swing_highs.append((i, float(highs[i])))
        if lows[i] == min(lows[i - swing_window : i + swing_window + 1]):
            swing_lows.append((i, float(lows[i])))

    # Market structure & BOS / CHOCH
    structure = "RANGING / UNCLEAR"
    event = "None detected"
    last_close = float(closes[-1]) if n > 0 else 0.0
    if len(swing_highs) >= 2 and len(swing_lows) >= 2:
        hh = swing_highs[-1][1] > swing_highs[-2][1]
        hl = swing_lows[-1][1] > swing_lows[-2][1]
        lh = swing_highs[-1][1] < swing_highs[-2][1]
        ll = swing_lows[-1][1] < swing_lows[-2][1]
        if hh and hl:
            structure = "BULLISH (HH / HL)"
            if last_close > swing_highs[-1][1]:
                event = f"Bullish BOS above {swing_highs[-1][1]:.2f}"
            elif last_close < swing_lows[-1][1]:
                event = f"Bearish CHOCH below {swing_lows[-1][1]:.2f}"
        elif lh and ll:
            structure = "BEARISH (LH / LL)"
            if last_close < swing_lows[-1][1]:
                event = f"Bearish BOS below {swing_lows[-1][1]:.2f}"
            elif last_close > swing_highs[-1][1]:
                event = f"Bullish CHOCH above {swing_highs[-1][1]:.2f}"

    # Fair Value Gaps (last 30 candles)
    fvgs = []
    start = max(2, n - 30)
    for i in range(start, n):
        if lows[i] > highs[i - 2]:
            fvgs.append(f"Bullish FVG: {highs[i-2]:.2f} - {lows[i]:.2f}")
        elif highs[i] < lows[i - 2]:
            fvgs.append(f"Bearish FVG: {highs[i]:.2f} - {lows[i-2]:.2f}")

    # Liquidity zones
    bsl = round(max([p for _, p in swing_highs[-3:]], default=float(highs.max())), 2)
    ssl = round(min([p for _, p in swing_lows[-3:]], default=float(lows.min())), 2)

    # Approximate Order Blocks (last opposite candle before strong move)
    order_blocks = []
    for i in range(max(1, n - 25), n - 1):
        body = abs(closes[i + 1] - opens[i + 1])
        prev_body = abs(closes[i] - opens[i])
        if body > prev_body * 1.8 and body > 0:
            if closes[i] < opens[i] and closes[i + 1] > opens[i + 1]:
                order_blocks.append(f"Bullish OB: {lows[i]:.2f} - {highs[i]:.2f}")
            elif closes[i] > opens[i] and closes[i + 1] < opens[i + 1]:
                order_blocks.append(f"Bearish OB: {lows[i]:.2f} - {highs[i]:.2f}")

    return {
        "structure": structure,
        "bos_choch": event,
        "buy_side_liquidity": bsl,
        "sell_side_liquidity": ssl,
        "recent_fvgs": fvgs[-5:] if fvgs else ["None in last 30 candles"],
        "recent_order_blocks": order_blocks[-4:] if order_blocks else ["None detected"],
    }
