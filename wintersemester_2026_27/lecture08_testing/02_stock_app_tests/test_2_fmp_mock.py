"""2 · MOCKS: test data.fetch_prices WITHOUT calling FMP.
We replace requests.get by a fake that returns a recorded answer. The test is fast, free, works offline,
and gives the same result every day (the real API gives new prices every day)."""
import pytest
import requests

import data

# what FMP really answers (shortened): NEWEST day first, the price is called 'price'
FMP_ANSWER = [
    {"symbol": "AAPL", "date": "2026-11-27", "price": 232.10, "volume": 41_000_000},
    {"symbol": "AAPL", "date": "2026-11-26", "price": 230.00, "volume": 39_000_000},
    {"symbol": "AAPL", "date": "2026-11-25", "price": 228.50, "volume": 45_000_000},
]


class FakeResponse:
    def __init__(self, payload, status=200):
        self.payload, self.status = payload, status

    def json(self):
        return self.payload

    def raise_for_status(self):
        if self.status >= 400:
            raise requests.HTTPError(f"{self.status} error")


@pytest.fixture
def calls(monkeypatch):
    """Replace requests.get inside data.py. Records every call, so we can check what was asked."""
    recorded = []

    def fake_get(url, params, timeout):
        recorded.append({"url": url, "params": params, "timeout": timeout})
        return FakeResponse(FMP_ANSWER)
    monkeypatch.setattr(data.requests, "get", fake_get)
    return recorded


def test_oldest_day_first(calls):
    df = data.fetch_prices("AAPL", 30)
    assert list(df["date"]) == ["2026-11-25", "2026-11-26", "2026-11-27"]   # reversed: oldest first


def test_price_becomes_close(calls):
    df = data.fetch_prices("AAPL", 30)
    assert list(df.columns) == ["date", "close", "volume"]
    assert df["close"].iloc[-1] == 232.10


def test_request_has_symbol_key_and_timeout(calls):
    data.fetch_prices("AAPL", 30)
    params = calls[0]["params"]
    assert params["symbol"] == "AAPL"
    assert params["apikey"] == "test-key"                          # the fake key from conftest.py
    assert calls[0]["timeout"] > 0                                 # without a timeout a dead API blocks forever


def test_unknown_symbol_gives_empty_table(monkeypatch):
    monkeypatch.setattr(data.requests, "get", lambda url, params, timeout: FakeResponse([]))
    assert data.fetch_prices("XYZ", 30).empty


def test_missing_api_key_is_a_clear_error(monkeypatch):
    monkeypatch.delenv("FMP_API_KEY")
    with pytest.raises(RuntimeError, match="FMP_API_KEY missing"):
        data.fetch_prices("AAPL", 30)


def test_http_error_is_raised(monkeypatch):
    monkeypatch.setattr(data.requests, "get", lambda url, params, timeout: FakeResponse([], status=500))
    with pytest.raises(requests.HTTPError):
        data.fetch_prices("AAPL", 30)
