"""DATA LAYER: everything that reads or writes data: the FMP API and the SQLite database.
Knows nothing about HTTP, indicators or the model."""
import os
import sqlite3
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests
from dotenv import find_dotenv, load_dotenv

load_dotenv(find_dotenv(usecwd=True))          # FMP_API_KEY comes from the .env file, never from the code
FMP_URL = "https://financialmodelingprep.com/stable/historical-price-eod/light"
DB_PATH = Path(__file__).parent / "stock.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS prices (
    symbol TEXT NOT NULL,
    date   TEXT NOT NULL,
    close  REAL NOT NULL,
    volume INTEGER,
    PRIMARY KEY (symbol, date)                 -- one row per symbol and day
);
CREATE TABLE IF NOT EXISTS predictions (
    symbol     TEXT NOT NULL,
    as_of      TEXT NOT NULL,                  -- last known day
    close      REAL NOT NULL,
    return_pct REAL NOT NULL,                  -- predicted return for the next trading day, in %
    close_next REAL NOT NULL,                  -- predicted close for the next trading day
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (symbol, as_of)
);
"""


# ---- external data: the FMP API
def fetch_prices(symbol, days):
    """DataFrame date, close, volume of the last `days` calendar days, oldest first. Empty = unknown symbol."""
    api_key = os.getenv("FMP_API_KEY")
    if not api_key:
        raise RuntimeError("FMP_API_KEY missing: put FMP_API_KEY=... into the .env file")
    start = (date.today() - timedelta(days=days)).isoformat()
    r = requests.get(FMP_URL, params={"symbol": symbol, "from": start, "apikey": api_key}, timeout=15)
    r.raise_for_status()
    rows = [{"date": x["date"], "close": x["price"], "volume": x.get("volume")} for x in reversed(r.json())]
    return pd.DataFrame(rows, columns=["date", "close", "volume"])


# ---- stored data: SQLite
def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row              # rows behave like dicts: row["close"]
    con.executescript(SCHEMA)                  # create the tables on first use
    return con


def save_prices(symbol, prices):
    with connect() as con:                     # 'with': commit at the end, or roll back on an error
        con.executemany(
            "INSERT INTO prices VALUES (?, ?, ?, ?) "
            "ON CONFLICT (symbol, date) DO UPDATE SET close = excluded.close, volume = excluded.volume",
            [(symbol, r.date, r.close, r.volume) for r in prices.itertuples()])


def save_prediction(p):
    with connect() as con:
        con.execute(
            "INSERT INTO predictions (symbol, as_of, close, return_pct, close_next) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT (symbol, as_of) DO UPDATE SET return_pct = excluded.return_pct, "
            "close_next = excluded.close_next, created_at = datetime('now')",
            (p["symbol"], p["as_of"], p["close"], p["return_pct"], p["close_next"]))


def get_predictions(symbol, n=10):
    with connect() as con:
        rows = con.execute("SELECT * FROM predictions WHERE symbol = ? ORDER BY as_of DESC LIMIT ?",
                           (symbol, n)).fetchall()
    return [dict(r) for r in rows]
