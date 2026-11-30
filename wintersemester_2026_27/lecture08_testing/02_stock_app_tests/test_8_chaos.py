"""8 · FAULT INJECTION, the small brother of chaos engineering.
We break one part on purpose (FMP slow, Ollama off, model file gone) and check two things:
  1. the broken feature fails with a clear HTTP status, not a crash (500)
  2. everything else keeps working (graceful degradation)
Real chaos engineering does this in production with real traffic (Netflix Chaos Monkey); we do it in a test."""
import pytest
import requests
from fastapi.testclient import TestClient

import app
import data
import logic


@pytest.fixture
def client():
    return TestClient(app.app, raise_server_exceptions=False)     # behave like a real server: crash -> 500


@pytest.fixture
def fmp_down(monkeypatch):
    def timeout(*args, **kwargs):
        raise requests.Timeout("FMP did not answer within 15 s")
    monkeypatch.setattr(data.requests, "get", timeout)


@pytest.fixture
def ollama_down(monkeypatch):
    def refused(*args, **kwargs):
        raise ConnectionError("Failed to connect to Ollama")       # what the ollama package raises
    monkeypatch.setattr(app.agent.ollama, "chat", refused)


@pytest.fixture
def model_missing(monkeypatch, tmp_path):
    monkeypatch.setattr(logic, "MODEL_PATH", tmp_path / "no_model.joblib")


# ---- FMP down
def test_fmp_down_prices_is_502(client, fmp_down):
    r = client.get("/api/prices/AAPL")
    assert r.status_code == 502
    assert "FMP" in r.json()["detail"]


@pytest.mark.xfail(strict=True, reason="BUG found by this test: app.py predict() does not catch "
                                       "requests.RequestException -> 500 instead of 502. Exercise 1: fix it.")
def test_fmp_down_predict_is_502(client, fmp_down, fake_model):
    assert client.post("/api/predict/AAPL").status_code == 502


def test_fmp_down_history_still_works(client, fmp_down):
    data.save_prediction({"symbol": "AAPL", "as_of": "2026-11-27", "close": 232.1,
                          "return_pct": 0.5, "close_next": 233.26})
    r = client.get("/api/predictions/AAPL")                        # reads only SQLite, needs no FMP
    assert r.status_code == 200 and len(r.json()) == 1


# ---- Ollama down
def test_ollama_down_chat_is_503(client, ollama_down):
    r = client.post("/api/chat", json={"messages": [{"role": "user", "content": "hi"}]})
    assert r.status_code == 503
    assert "ollama serve" in r.json()["detail"]                    # the message tells you what to do


def test_ollama_down_charts_still_work(client, ollama_down, fake_fmp):
    assert client.get("/api/prices/AAPL").status_code == 200


# ---- model file missing
def test_model_missing_predict_is_503(client, model_missing, fake_fmp):
    r = client.post("/api/predict/AAPL")
    assert r.status_code == 503
    assert "notebook" in r.json()["detail"]


def test_model_missing_charts_still_work(client, model_missing, fake_fmp):
    assert client.get("/api/prices/AAPL").status_code == 200
