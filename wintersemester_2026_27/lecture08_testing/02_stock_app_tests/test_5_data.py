"""5 · DATA TESTS: in ML, the data is part of the program. Bad data -> bad model, and no exception tells you.
Part A checks our feature code on known data (always runs).
Part B checks the REAL data from FMP (only with:  pytest -m live)."""
import pandas as pd
import pytest

import data
import indicators

WARMUP = 50                                     # SMA50 needs 50 days; before that the features are NaN


# ---- A · features on known data
def test_no_nan_after_warmup(prices):
    f = indicators.make_features(prices).iloc[WARMUP:]
    assert not f.isna().any().any()


def test_features_in_plausible_ranges(prices):
    f = indicators.make_features(prices).iloc[WARMUP:]
    assert f["rsi14"].between(0, 100).all()
    assert (f["vol20"] > 0).all()
    assert f["bb_pos"].between(-1, 2).all()     # mostly 0..1, a little outside when the price breaks out


def test_no_look_ahead(prices):
    """The most important ML data test: the features of day t must not use day t+1.
    If they did, the model would be great in training and useless in real life (data leakage).
    Check: features of day 200 are the same whether we know the days after it or not."""
    with_future = indicators.make_features(prices).iloc[200]
    without_future = indicators.make_features(prices.iloc[:201]).iloc[200]
    pd.testing.assert_series_equal(with_future, without_future)


# ---- B · the real data from FMP
@pytest.fixture(scope="module")
def real_prices_cache():
    return {}


@pytest.fixture
def real_prices(real_fmp, real_prices_cache):
    if "AAPL" not in real_prices_cache:                            # download once for all live tests
        real_prices_cache["AAPL"] = data.fetch_prices("AAPL", 365)
    return real_prices_cache["AAPL"]


@pytest.mark.live
def test_fmp_schema(real_prices):
    assert list(real_prices.columns) == ["date", "close", "volume"]
    assert len(real_prices) > 200                                  # ~250 trading days per year


@pytest.mark.live
def test_fmp_values(real_prices):
    assert real_prices["close"].notna().all()
    assert (real_prices["close"] > 0).all()
    assert real_prices["date"].is_unique
    assert real_prices["date"].is_monotonic_increasing


@pytest.mark.live
def test_fmp_no_big_gaps(real_prices):
    gaps = pd.to_datetime(real_prices["date"]).diff().dt.days.dropna()
    assert gaps.max() <= 5                                         # weekend + holiday, not a missing week


@pytest.mark.live
def test_fmp_no_absurd_jumps(real_prices):
    # a stock split (e.g. 4:1) looks like -75 % in one day and would poison the features
    daily = real_prices["close"].pct_change().abs().dropna()
    assert daily.max() < 0.30
