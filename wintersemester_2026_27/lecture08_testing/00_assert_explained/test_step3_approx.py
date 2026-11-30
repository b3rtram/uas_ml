"""Step 3 · pytest.approx: comparing floats.  Run:  pytest test_step3_approx.py -v

A float has ~16 significant digits in binary. 0.1 has no exact binary form (like 1/3 in decimal),
so small rounding errors appear:  0.1 + 0.2 = 0.30000000000000004.
== asks 'exactly equal?'. approx asks 'equal up to a small tolerance?'.
"""
import math

import pytest


def test_the_problem():
    assert 0.1 + 0.2 != 0.3                        # yes, really: this assert PASSES
    assert 0.1 + 0.2 == 0.30000000000000004


def test_approx_solves_it():
    assert 0.1 + 0.2 == pytest.approx(0.3)


def test_from_the_stock_app():
    change = (110 / 100 - 1) * 100                 # 10.000000000000009, not 10.0
    assert change != 10.0
    assert change == pytest.approx(10.0)


# How big is the tolerance?  Default: rel=1e-6 (one millionth of the expected value), abs=1e-12.
# pytest takes the LARGER of the two:  tolerance = max(1e-6 * |expected|, 1e-12)
#   expected 0.3   -> tolerance = max(3e-7, 1e-12) = 3e-7    -> everything in [0.2999997, 0.3000003] is equal
#   expected 10.0  -> tolerance = 1e-5
#   expected 0.0   -> tolerance = 1e-12  (relative to 0 is 0, so only abs is left)

def test_default_tolerance_by_hand():
    assert 0.3000002 == pytest.approx(0.3)         # off by 2e-7 < 3e-7 -> equal
    assert 0.3000004 != pytest.approx(0.3)         # off by 4e-7 > 3e-7 -> not equal


def test_own_tolerance_abs():
    # abs = 'at most this far away', in the units of the value. Good for % values:
    rsi = 85.714285
    assert rsi == pytest.approx(85.714, abs=0.001)            # within 0.001 RSI points


def test_own_tolerance_rel():
    # rel = 'at most this fraction away'. rel=0.01 -> 1 %
    predicted, actual = 233.0, 232.1
    assert predicted == pytest.approx(actual, rel=0.01)       # 0.9 off, 1 % of 232.1 = 2.32 -> ok


def test_near_zero_needs_abs():
    tiny = 1e-10                                    # e.g. a return that should be 0 after rounding
    assert tiny != pytest.approx(0.0)               # default abs=1e-12 is too strict here
    assert tiny == pytest.approx(0.0, abs=1e-9)


def test_lists_element_by_element():
    returns = [(102 / 100 - 1) * 100, (101 / 102 - 1) * 100, (105 / 101 - 1) * 100]
    assert returns == pytest.approx([2.0, -0.980, 3.960], abs=0.001)


def test_same_thing_without_pytest():
    # math.isclose is the Python standard library version (default rel=1e-9: stricter than approx)
    assert math.isclose(0.1 + 0.2, 0.3)
