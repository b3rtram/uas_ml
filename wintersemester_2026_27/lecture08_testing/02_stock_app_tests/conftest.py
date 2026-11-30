"""Shared fixtures. pytest loads conftest.py automatically; every test can ask for these by name."""
import os
from datetime import date

import numpy as np
import pandas as pd
import pytest

import data
import logic

REAL_FMP_KEY = os.getenv("FMP_API_KEY")    # read from .env when data.py is imported, before any fake key


@pytest.fixture(autouse=True)                   # autouse: runs for EVERY test, without being asked
def isolated(tmp_path, monkeypatch):
    """Each test gets its own empty database file and a fresh model cache.
    Without this, tests would write into the real backend/stock.db and influence each other."""
    monkeypatch.setattr(data, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setenv("FMP_API_KEY", "test-key")  # a fake key: tests never need the real one
    logic.load_model.cache_clear()                  # @functools.cache would keep a model from another test


@pytest.fixture
def prices():
    """300 trading days up to today, a reproducible random walk around $100 (illustrative data)."""
    days = pd.bdate_range(end=date.today(), periods=300)
    rng = np.random.default_rng(42)
    close = 100 * np.cumprod(1 + rng.normal(0, 0.015, len(days)))
    return pd.DataFrame({"date": days.strftime("%Y-%m-%d"), "close": close.round(2),
                         "volume": rng.integers(1_000_000, 5_000_000, len(days))})


@pytest.fixture
def fake_fmp(monkeypatch, prices):
    """Replaces the FMP download: data.fetch_prices returns our prices, without internet.
    Unknown symbols ('XYZ') return an empty table, like the real API."""
    def fetch(symbol, days):
        return prices if symbol != "XYZ" else prices.iloc[0:0]
    monkeypatch.setattr(data, "fetch_prices", fetch)


class FakeModel:
    """Stands in for the RandomForest: always predicts +0.5 %. Lets us test the app without a trained model."""
    def predict(self, X):
        return np.full(len(X), 0.5)


@pytest.fixture
def fake_model(monkeypatch):
    monkeypatch.setattr(logic, "load_model", lambda: {"model": FakeModel(), "features": []})


@pytest.fixture
def real_fmp(monkeypatch):
    """For the live tests: put the real key back. Skips the test if there is none (e.g. in CI)."""
    if not REAL_FMP_KEY:
        pytest.skip("no FMP_API_KEY in .env")
    monkeypatch.setenv("FMP_API_KEY", REAL_FMP_KEY)
