"""BUSINESS LAYER: what the app does: prices -> indicators -> model -> prediction.
Knows nothing about HTTP and writes no SQL: it asks the data layer."""
import functools
from datetime import date, timedelta
from pathlib import Path

import joblib

import data
import indicators

MODEL_PATH = Path(__file__).parent / "models" / "stock_model.joblib"
WARMUP_DAYS = 120                              # extra calendar days, so SMA50 and MACD are ready on day 1


class UnknownSymbol(Exception):
    pass


class ModelMissing(Exception):
    pass


@functools.cache                               # load once, at the first prediction
def load_model():
    if not MODEL_PATH.exists():
        raise ModelMissing("no model yet: run notebook/Session07_Train_Model.ipynb first")
    return joblib.load(MODEL_PATH)             # dict: model, features, metrics (see the notebook)


def load_prices(symbol, days):
    """Fetch from FMP, store in SQLite, return the DataFrame (with warm-up days)."""
    prices = data.fetch_prices(symbol, days + WARMUP_DAYS)
    if len(prices) < 60:
        raise UnknownSymbol(symbol)
    data.save_prices(symbol, prices)
    return prices


def prices_with_indicators(symbol, days=180):
    """For the chart: one dict per day with close and all indicators, only the last `days` days."""
    symbol = symbol.upper()
    d = indicators.add_indicators(load_prices(symbol, days))
    d = d[d["date"] >= (date.today() - timedelta(days=days)).isoformat()]
    d = d.drop(columns="volume").round(3)
    return d.astype(object).where(d.notna(), None).to_dict(orient="records")   # NaN -> None -> JSON null


def predict_next_day(symbol):
    symbol = symbol.upper()
    bundle = load_model()
    prices = load_prices(symbol, 200)
    X = indicators.make_features(prices).iloc[[-1]]           # features of the newest day
    return_pct = float(bundle["model"].predict(X)[0])
    close = float(prices["close"].iloc[-1])
    p = {"symbol": symbol, "as_of": prices["date"].iloc[-1], "close": close,
         "return_pct": round(return_pct, 3), "close_next": round(close * (1 + return_pct / 100), 2)}
    data.save_prediction(p)
    return p


def indicator_summary(symbol):
    """The newest indicator values in plain words. Used by the agent."""
    symbol = symbol.upper()
    last = indicators.add_indicators(load_prices(symbol, 100)).iloc[-1]
    rsi = last["rsi14"]
    return {"symbol": symbol, "date": last["date"], "close": round(last["close"], 2),
            "sma20": round(last["sma20"], 2), "sma50": round(last["sma50"], 2),
            "trend": "up (close above SMA50)" if last["close"] > last["sma50"] else "down (close below SMA50)",
            "rsi14": round(rsi, 1),
            "rsi_meaning": "overbought" if rsi > 70 else "oversold" if rsi < 30 else "neutral",
            "macd_hist": round(last["macd_hist"], 3),
            "momentum": "rising (MACD above signal)" if last["macd_hist"] > 0 else "falling (MACD below signal)"}


def history(symbol):
    return data.get_predictions(symbol.upper())
