"""3 · INTEGRATION TESTS: our code + a REAL SQLite database.
No mock here: we want to know if the SQL really works. Each test gets its own empty file (conftest.py)."""
import pandas as pd

import data

PREDICTION = {"symbol": "AAPL", "as_of": "2026-11-27", "close": 232.10, "return_pct": 0.5, "close_next": 233.26}


def count(table):
    with data.connect() as con:
        return con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_database_starts_empty():
    assert count("prices") == 0 and count("predictions") == 0


def test_save_and_read_prediction():
    data.save_prediction(PREDICTION)
    rows = data.get_predictions("AAPL")
    assert len(rows) == 1
    assert rows[0]["close_next"] == 233.26


def test_same_day_twice_is_one_row():
    # the upsert: predicting AAPL twice on the same day updates the row instead of adding a second one
    data.save_prediction(PREDICTION)
    data.save_prediction({**PREDICTION, "return_pct": -0.2, "close_next": 231.64})
    rows = data.get_predictions("AAPL")
    assert len(rows) == 1
    assert rows[0]["return_pct"] == -0.2                           # the newer value wins


def test_prices_upsert():
    df = pd.DataFrame({"date": ["2026-11-26", "2026-11-27"], "close": [230.0, 232.1], "volume": [1, 2]})
    data.save_prices("AAPL", df)
    data.save_prices("AAPL", df)                                   # the same days again
    assert count("prices") == 2


def test_history_is_newest_first_and_per_symbol():
    data.save_prediction({**PREDICTION, "as_of": "2026-11-26"})
    data.save_prediction(PREDICTION)
    data.save_prediction({**PREDICTION, "symbol": "MSFT"})
    rows = data.get_predictions("AAPL")
    assert [r["as_of"] for r in rows] == ["2026-11-27", "2026-11-26"]


def test_sql_injection_is_harmless():
    # the ? placeholders make the input plain text, never SQL
    data.save_prediction(PREDICTION)
    assert data.get_predictions("AAPL'; DROP TABLE predictions; --") == []
    assert count("predictions") == 1                               # table still there
