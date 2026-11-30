"""pytest in 5 ideas. Start:  pytest -v   (in this folder)

pytest finds every file test_*.py, runs every function test_*, and a test passes if no assert fails."""
import pytest

from returns import daily_returns, pct_change


# 1 · a test = call the function with numbers you can compute by hand, assert the result
def test_price_goes_up():
    assert pct_change(100, 150) == 50.0          # 150 / 100 = 1.5 -> 0.5 -> 50 %


# 2 · floats: never compare with ==. (102 / 100 - 1) * 100 = 2.0000000000000018, not 2.0
#     Try it: replace pytest.approx(2.0) by 2.0 and watch the test fail.
def test_float_needs_approx():
    assert pct_change(100, 102) == pytest.approx(2.0)


# 3 · errors are behaviour too: test that the function refuses bad input
def test_zero_price_is_refused():
    with pytest.raises(ValueError, match="must not be 0"):
        pct_change(0, 100)


# 4 · one test, many cases: a table of input -> expected output
@pytest.mark.parametrize("old, new, expected", [
    (100, 102, 2.0),
    (100, 98, -2.0),
    (50, 50, 0.0),
    (200, 100, -50.0),
])
def test_pct_change_table(old, new, expected):
    assert pct_change(old, new) == pytest.approx(expected)


# 5 · fixtures: test data that several tests share. pytest passes it in by the parameter name.
@pytest.fixture
def closes():
    return [100, 102, 101, 105]                   # the same four prices as in the Session 7 notebook


def test_one_return_less_than_prices(closes):
    assert len(daily_returns(closes)) == len(closes) - 1


def test_daily_returns_by_hand(closes):
    # 100 -> 102: +2 %,   102 -> 101: -0.98 %,   101 -> 105: +3.96 %
    assert daily_returns(closes) == pytest.approx([2.0, -0.980, 3.960], abs=0.001)
