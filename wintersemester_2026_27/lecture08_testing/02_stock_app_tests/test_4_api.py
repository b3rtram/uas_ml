"""4 · API TESTS: send HTTP requests to the FastAPI app without starting a server.
TestClient calls app.py directly. FMP and the model are replaced by fakes (conftest.py),
the database is real (a temporary file). So this tests: app.py + logic.py + indicators.py + data.py together."""
import pytest
from fastapi.testclient import TestClient

import app


@pytest.fixture
def client():
    return TestClient(app.app)


def test_prices_endpoint(client, fake_fmp):
    r = client.get("/api/prices/AAPL?days=30")
    assert r.status_code == 200
    rows = r.json()
    assert 15 <= len(rows) <= 23                                   # ~21 trading days in 30 calendar days
    assert {"date", "close", "sma20", "rsi14", "macd_hist", "bb_up"} <= rows[0].keys()


def test_symbol_is_case_insensitive(client, fake_fmp):
    assert client.get("/api/prices/aapl").status_code == 200


def test_unknown_symbol_is_404(client, fake_fmp):
    r = client.get("/api/prices/XYZ")
    assert r.status_code == 404
    assert "XYZ" in r.json()["detail"]


def test_predict(client, fake_fmp, fake_model, prices):
    r = client.post("/api/predict/AAPL")
    assert r.status_code == 200
    p = r.json()
    assert p["return_pct"] == 0.5                                  # what FakeModel always says
    assert p["close"] == prices["close"].iloc[-1]
    assert p["close_next"] == pytest.approx(p["close"] * 1.005, abs=0.01)


def test_predict_is_stored_in_history(client, fake_fmp, fake_model):
    client.post("/api/predict/AAPL")
    history = client.get("/api/predictions/AAPL").json()
    assert len(history) == 1 and history[0]["symbol"] == "AAPL"


def test_wrong_method_is_405(client):
    assert client.get("/api/predict/AAPL").status_code == 405      # predict needs POST


def test_chat_needs_messages(client):
    assert client.post("/api/chat", json={}).status_code == 422    # pydantic checks the body for us
