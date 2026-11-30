"""Step 4 · pytest.raises: the test PASSES when an error happens.  Run:  pytest test_step4_raises.py -v

Refusing bad input is behaviour too. 'Price 0' must give a clear error, not a ZeroDivisionError deep inside.
"""
import pytest


def pct_change(old, new):
    if old == 0:
        raise ValueError("old price must not be 0")
    return (new / old - 1) * 100


def test_error_is_raised():
    with pytest.raises(ValueError):                # inside this block an error MUST happen
        pct_change(0, 100)
    # no ValueError in the block -> the test FAILS with 'DID NOT RAISE'


def test_error_message():
    with pytest.raises(ValueError, match="must not be 0"):    # match = this text must be in the message
        pct_change(0, 100)


def test_look_at_the_error():
    with pytest.raises(ValueError) as error:
        pct_change(0, 100)
    assert str(error.value) == "old price must not be 0"


def test_good_input_raises_nothing():
    # no pytest.raises needed: an unexpected error makes the test fail anyway
    assert pct_change(100, 150) == 50.0


def test_python_errors_too():
    with pytest.raises(ZeroDivisionError):
        1 / 0
    with pytest.raises(KeyError):
        {"close": 232.1}["price"]
