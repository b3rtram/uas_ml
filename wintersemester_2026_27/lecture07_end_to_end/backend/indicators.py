"""TECHNICAL INDICATORS: numbers traders compute from past prices.
Used by the notebook (training) AND by the backend (prediction). One file for both, so the model
always gets exactly the features it was trained with."""
import pandas as pd

# The model's inputs, in this order. All are scale-free (percent, 0..100, 0..1), so a $50 stock
# and a $500 stock give comparable numbers and one model works for every symbol.
FEATURES = ["ret_0", "ret_1", "ret_2", "ret_3", "ret_4",      # daily return today, yesterday, ... in %
            "dist_sma20", "dist_sma50",                       # how far above/below the moving average, in %
            "rsi14",                                          # 0..100, above 70 'overbought', below 30 'oversold'
            "macd_hist_pct",                                  # MACD histogram in % of the price: momentum
            "bb_pos",                                         # position in the Bollinger band: 0 = lower, 1 = upper
            "vol20"]                                          # volatility: std of the daily returns, 20 days


def sma(close, n):
    """Simple moving average: mean of the last n closes."""
    return close.rolling(n).mean()


def ema(close, n):
    """Exponential moving average: recent days count more. Weight of today = 2 / (n + 1)."""
    return close.ewm(span=n, adjust=False).mean()


def rsi(close, n=14):
    """Relative Strength Index, simple version: average gain vs. average loss of the last n days.
    (Trading platforms often smooth differently (Wilder), their values differ slightly.)"""
    change = close.diff()
    gain = change.clip(lower=0).rolling(n).mean()
    loss = (-change.clip(upper=0)).rolling(n).mean()
    return 100 - 100 / (1 + gain / loss)


def add_indicators(df):
    """df with a 'close' column, oldest day first -> the same df plus one column per indicator."""
    c = df["close"]
    df = df.copy()
    df["sma20"], df["sma50"] = sma(c, 20), sma(c, 50)
    std20 = c.rolling(20).std()
    df["bb_up"], df["bb_low"] = df["sma20"] + 2 * std20, df["sma20"] - 2 * std20     # Bollinger bands
    df["rsi14"] = rsi(c, 14)
    df["macd"] = ema(c, 12) - ema(c, 26)                                             # fast minus slow trend
    df["macd_signal"] = ema(df["macd"], 9)
    df["macd_hist"] = df["macd"] - df["macd_signal"]
    return df


def make_features(df):
    """df with 'close' -> DataFrame with the FEATURES columns (same rows; the first ~50 rows are NaN)."""
    d = add_indicators(df)
    ret = d["close"].pct_change() * 100
    f = pd.DataFrame(index=d.index)
    for i in range(5):
        f[f"ret_{i}"] = ret.shift(i)
    f["dist_sma20"] = (d["close"] / d["sma20"] - 1) * 100
    f["dist_sma50"] = (d["close"] / d["sma50"] - 1) * 100
    f["rsi14"] = d["rsi14"]
    f["macd_hist_pct"] = d["macd_hist"] / d["close"] * 100
    f["bb_pos"] = (d["close"] - d["bb_low"]) / (d["bb_up"] - d["bb_low"])
    f["vol20"] = ret.rolling(20).std()
    return f[FEATURES]
