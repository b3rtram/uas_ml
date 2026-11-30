"""6 · MODEL TESTS: the code can be 100 % correct and the model still useless.
These tests load the REAL trained model (backend/models/stock_model.joblib from the Session 7 notebook).
No model file (e.g. on a fresh clone or in CI): the tests are skipped, not failed."""
import math

import pytest

import indicators
import logic


@pytest.fixture
def bundle():
    if not logic.MODEL_PATH.exists():
        pytest.skip("no trained model: run the Session 7 notebook first")
    return logic.load_model()


def predict(bundle, prices):
    X = indicators.make_features(prices).iloc[[-1]]
    return float(bundle["model"].predict(X)[0])


def test_training_and_serving_use_the_same_features(bundle):
    # the notebook stored the feature list it trained with; the backend computes indicators.FEATURES.
    # Different order or a new column = the model gets the wrong numbers, silently (training/serving skew).
    assert bundle["features"] == indicators.FEATURES


def test_prediction_is_plausible(bundle, prices):
    r = predict(bundle, prices)
    assert math.isfinite(r)
    assert -10 < r < 10                                            # a daily return in %, not 500


def test_same_input_same_output(bundle, prices):
    # with == this test was FLAKY: red in ~5 of 6 runs. The forest has n_jobs=-1, the 200 trees are
    # added up in parallel in a different order each time: 0.2162357686316852 vs. ...523 vs. ...525.
    # Same model, same input, last digit differs. approx says what we mean: 'the same, up to rounding'.
    assert predict(bundle, prices) == pytest.approx(predict(bundle, prices), rel=1e-9)


def test_price_level_does_not_matter(bundle, prices):
    # invariance test: the same chart at $10 or at $1000 must give the same forecast,
    # because all features are in % (scale-free). A raw-price feature would break this test.
    cheap = prices.assign(close=prices["close"] / 10)
    expensive = prices.assign(close=prices["close"] * 10)
    assert predict(bundle, cheap) == pytest.approx(predict(bundle, expensive))


@pytest.mark.xfail(strict=True, reason="known since Session 7: the model does NOT beat 'tomorrow = today'")
def test_model_beats_baseline(bundle):
    """The quality gate. The notebook stored both errors on the test year:
    model MAE 1.543 %, baseline MAE 1.519 %  ->  the model is worse than doing nothing.
    xfail = 'we know it fails'. strict=True: once a better model passes, pytest reminds us to remove xfail.
    See it red:  pytest test_6_model.py --runxfail"""
    assert bundle["mae_model"] < bundle["mae_baseline"]
