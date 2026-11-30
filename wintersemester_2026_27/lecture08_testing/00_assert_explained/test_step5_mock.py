"""Step 5 · mocks: replace a part you can't control by a fake.  Run:  pytest test_step5_mock.py -v

latest_price() calls a web API. A test against the real API would be:
  slow (network), flaky (offline, rate limit), need a key, and the price changes every second -> no fixed expected value.
So we replace requests.get by our own function for the duration of ONE test. That fake is called a mock.
"""
from unittest.mock import Mock

import requests


# ---- the code under test (in the Stock App this is data.fetch_prices)
URL = "https://api.example.invalid/quote"                      # .invalid: this domain can never exist


def latest_price(symbol):
    r = requests.get(URL, params={"symbol": symbol}, timeout=5)
    r.raise_for_status()                                       # HTTP 4xx/5xx -> exception
    return r.json()[0]["price"]


def latest_price_or_none(symbol):
    try:
        return latest_price(symbol)
    except requests.RequestException:                          # timeout, no connection, HTTP error
        return None


# ---- a fake answer: just enough to look like a requests.Response
class FakeResponse:
    def __init__(self, data, status=200):
        self.data, self.status_code = data, status

    def json(self):
        return self.data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


# 1 · monkeypatch: swap requests.get for our own function. pytest puts the real one back after the test.
def test_fake_answer(monkeypatch):
    def fake_get(url, params, timeout):
        return FakeResponse([{"symbol": "AAPL", "price": 232.1}])
    monkeypatch.setattr(requests, "get", fake_get)

    assert latest_price("AAPL") == 232.1                       # no internet involved, always the same number


# 2 · the fake can also LOOK at how it was called: did our code send the right request?
def test_request_is_correct(monkeypatch):
    calls = []

    def fake_get(url, params, timeout):
        calls.append({"url": url, "params": params, "timeout": timeout})
        return FakeResponse([{"price": 1.0}])
    monkeypatch.setattr(requests, "get", fake_get)

    latest_price("MSFT")

    assert len(calls) == 1                                     # exactly one request, not zero, not a loop
    assert calls[0]["params"] == {"symbol": "MSFT"}
    assert calls[0]["timeout"] == 5                            # without timeout the app could hang forever


# 3 · the fake can BREAK on purpose: errors you can't produce with the real API on demand
def test_timeout_gives_none(monkeypatch):
    def fake_get(url, params, timeout):
        raise requests.Timeout("no answer within 5 s")
    monkeypatch.setattr(requests, "get", fake_get)

    assert latest_price_or_none("AAPL") is None                # no crash


def test_http_error_gives_none(monkeypatch):
    def fake_get(url, params, timeout):                        # same parameters as our call to requests.get
        return FakeResponse({}, status=401)                    # 401 = wrong API key
    monkeypatch.setattr(requests, "get", fake_get)             # requests.get = fake_get, undone after the test
    # the same in one line, with lambda (= a function without a name):
    # monkeypatch.setattr(requests, "get", lambda url, params, timeout: FakeResponse({}, status=401))

    assert latest_price_or_none("AAPL") is None                # 401 -> HTTPError -> caught -> None


# 4 · unittest.mock.Mock: the same, ready-made. It records every call by itself.
def test_with_mock_object(monkeypatch):
    fake_get = Mock(return_value=FakeResponse([{"price": 232.1}]))   # return_value = what every call returns
    monkeypatch.setattr(requests, "get", fake_get)

    assert latest_price("AAPL") == 232.1
    fake_get.assert_called_once_with(URL, params={"symbol": "AAPL"}, timeout=5)


def test_with_mock_side_effect(monkeypatch):
    fake_get = Mock(side_effect=requests.ConnectionError("offline"))  # side_effect = an exception: raise it
    monkeypatch.setattr(requests, "get", fake_get)

    assert latest_price_or_none("AAPL") is None
    assert fake_get.call_count == 1


# 5 · monkeypatch cleans up: after the test (or after undo) requests.get is the real one again
def test_monkeypatch_undo(monkeypatch):
    real_get = requests.get
    monkeypatch.setattr(requests, "get", Mock())
    assert requests.get is not real_get
    monkeypatch.undo()                                         # pytest does this by itself at the end of every test
    assert requests.get is real_get


# Careful: a mock tests YOUR code, not the API. If the real API renames 'price' to 'last',
# all these tests stay green and the app is broken. That is what the live tests in 02_stock_app_tests are for.
