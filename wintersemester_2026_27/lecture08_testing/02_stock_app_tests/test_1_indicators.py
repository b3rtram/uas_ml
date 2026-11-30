"""1 · UNIT TESTS: one function, numbers computed by hand, no network, no database. Milliseconds each.
The numbers are the ones from the Session 7 notebook: closes 100, 102, 101, 105."""
import math

import pandas as pd
import pytest

import indicators

CLOSE = pd.Series([100.0, 102.0, 101.0, 105.0])


def test_sma_by_hand():
    # (100 + 102 + 101) / 3 = 101.0      (102 + 101 + 105) / 3 = 102.667
    sma = indicators.sma(CLOSE, 3)
    assert math.isnan(sma[0]) and math.isnan(sma[1])        # not enough days yet
    assert sma[2] == pytest.approx(101.0)
    assert sma[3] == pytest.approx(102.667, abs=0.001)


def test_ema_by_hand():
    # n = 3 -> weight of today = 2 / (3 + 1) = 0.5
    # 100 | 0.5*102 + 0.5*100 = 101 | 0.5*101 + 0.5*101 = 101 | 0.5*105 + 0.5*101 = 103
    assert list(indicators.ema(CLOSE, 3)) == pytest.approx([100, 101, 101, 103])


def test_ema_reacts_faster_than_sma():
    # last day jumps to 105: EMA 103 is closer to it than SMA 102.667
    assert indicators.ema(CLOSE, 3).iloc[-1] > indicators.sma(CLOSE, 3).iloc[-1]


def test_rsi_by_hand():
    # changes +2, -1, +4 -> avg gain (2+0+4)/3 = 2, avg loss (0+1+0)/3 = 0.333
    # RS = 2 / 0.333 = 6 -> RSI = 100 - 100 / (1 + 6) = 85.714
    assert indicators.rsi(CLOSE, 3).iloc[-1] == pytest.approx(85.714, abs=0.001)


# ---- edge cases: where bugs live
def test_rsi_only_gains_is_100():
    rising = pd.Series([100.0, 101, 102, 103, 104])
    assert indicators.rsi(rising, 3).iloc[-1] == 100              # loss = 0 -> RS = inf -> RSI 100


def test_rsi_flat_price_is_undefined():
    flat = pd.Series([100.0] * 5)
    assert math.isnan(indicators.rsi(flat, 3).iloc[-1])           # 0 / 0: no gain, no loss -> NaN


def test_bollinger_band_is_symmetric(prices):
    d = indicators.add_indicators(prices).dropna()
    upper_gap = d["bb_up"] - d["sma20"]
    lower_gap = d["sma20"] - d["bb_low"]
    assert (upper_gap - lower_gap).abs().max() < 1e-9             # both 2 standard deviations
    assert (upper_gap > 0).all()


def test_features_have_the_right_columns(prices):
    f = indicators.make_features(prices)
    assert list(f.columns) == indicators.FEATURES
    assert len(f) == len(prices)                                  # one feature row per day
