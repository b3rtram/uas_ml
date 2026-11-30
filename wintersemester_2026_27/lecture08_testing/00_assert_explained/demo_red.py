"""RED on purpose: every test here fails, to show what pytest prints.
pytest does NOT collect this file by itself (the name does not start with test_), so CI stays green.

Run all:       pytest demo_red.py
Run one:       pytest demo_red.py -k approx
Look at: which line failed, and the values pytest shows next to it.
"""
import pytest


def test_red_assert_shows_the_values():
    change = (150 / 100 - 1) * 100
    assert change == 40.0                          # pytest prints: assert 50.0 == 40.0


def test_red_stops_at_first_failure():
    assert 1 + 1 == 2                              # passes
    assert 1 + 1 == 3                              # fails here ...
    assert False, "never reached"                  # ... so this line never runs


def test_red_list_diff():
    assert [2.0, -0.98, 3.96] == [2.0, -0.98, 3.95]          # pytest points at index 2


def test_red_dict_diff():
    assert {"symbol": "AAPL", "close": 232.1} == {"symbol": "AAPL", "close": 233.0}


def test_red_float_without_approx():
    total = 0.1 + 0.2                              # in a variable, so pytest prints its value
    assert total == 0.3                            # pytest prints: assert 0.30000000000000004 == 0.3


def test_red_approx_tolerance_too_small():
    assert 0.3000004 == pytest.approx(0.3)         # pytest prints the tolerance: ± 3.0e-07


def test_red_message():
    rsi = 120.0
    assert 0 <= rsi <= 100, f"RSI must be between 0 and 100, got {rsi}"


def test_red_did_not_raise():
    with pytest.raises(ValueError):
        (102 / 100 - 1) * 100                      # no error -> 'DID NOT RAISE'


def test_red_unexpected_error():
    prices = {"close": 232.1}
    assert prices["price"] > 0                     # KeyError: not an assert, still a failed test


def test_red_mock_called_wrong():
    from unittest.mock import Mock
    fake_get = Mock()
    fake_get("https://api.example.invalid/quote", params={"symbol": "AAPL"}, timeout=5)
    fake_get.assert_called_once_with("https://api.example.invalid/quote", params={"symbol": "MSFT"}, timeout=5)
