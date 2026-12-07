# Session 8 · Testing: software tests and ML tests

We test the Stock App from Session 7, **without changing its code**. The tests import
`lecture07_end_to_end/backend/` directly (see `02_stock_app_tests/pytest.ini`).

| folder | what |
|---|---|
| `00_assert_explained/` | assert, approx, raises, mock step by step, plus `demo_red.py`: 10 tests that fail on purpose |
| `01_pytest_basics/` | pytest in 5 ideas: assert, approx, raises, parametrize, fixture |
| `02_stock_app_tests/` | 48 tests for the Stock App, through the whole test pyramid, in ~1 second (+ 4 live, + 4 LLM judge) |
| `../../.github/workflows/stock-app-tests.yml` | GitHub Actions: runs both on every push |

## Start

```bash
pip install -r 02_stock_app_tests/requirements-test.txt      # pytest, httpx

cd 00_assert_explained
python step1_plain_assert.py    # assert without pytest: the program stops
pytest -v                       # 29 passed
pytest demo_red.py              # 10 failed, on purpose: what red looks like

cd ../01_pytest_basics
pytest -v

cd ../02_stock_app_tests
pytest -v                       # offline, ~1 s: 46 passed, 2 xfailed, 8 deselected
pytest -m live -v               # the 4 tests against the real FMP API (needs FMP_API_KEY in .env)
pytest -m llm -v -s             # LLM as a judge: real gemma4 answers, a 2nd LLM call grades it (needs Ollama, ~1 min)
pytest --runxfail               # show the 2 known failures in red
pytest test_3_database.py -v    # one file
pytest -k chaos -v              # all tests with 'chaos' in the name
```

## The tests, bottom to top of the pyramid

| file | level | what it shows | replaced by a fake |
|---|---|---|---|
| `test_1_indicators.py` | unit | SMA, EMA, RSI with the hand numbers from the notebook; edge cases (flat price → RSI NaN) | nothing |
| `test_2_fmp_mock.py` | unit + mock | `fetch_prices` without internet: order, field names, API key, timeout | `requests.get` |
| `test_3_database.py` | integration | real SQLite in a temp file: upsert, history order, SQL injection | nothing |
| `test_4_api.py` | integration | FastAPI `TestClient`: 200, 404, 405, 422 | FMP, model |
| `test_5_data.py` | data | no NaN after warm-up, plausible ranges, **no look-ahead**; live: schema, gaps, splits | nothing / real FMP |
| `test_6_model.py` | model | same features in training and serving, plausible output, scale invariance, **beats baseline?** | nothing (real model) |
| `test_7_agent.py` | unit + mock | the agent loop: tool runs, result goes back, errors don't crash, endless loop stops | `ollama.chat` |
| `test_8_chaos.py` | fault injection | FMP down, Ollama down, model missing: clear status code, rest keeps working | the broken part |
| `test_9_llm_judge.py` | LLM as a judge | real agent answer graded by a 2nd LLM against a rubric (grounded, answers, disclaimer); the judge is tested first on 3 answers with a known verdict | the tools (so the true numbers are known) |

`conftest.py` holds what all tests share. Its `autouse` fixture gives **every** test its own empty database
and a fake API key: the tests never touch `backend/stock.db` and never depend on each other.

## Three things the tests found

1. **A bug** (`test_8_chaos.py::test_fmp_down_predict_is_502`): when FMP times out, `/api/prices` answers 502,
   but `/api/predict` answers **500**. `app.py` catches `requests.RequestException` only in `prices()`.
   Marked `xfail(strict=True)`: the suite stays green, and once the bug is fixed pytest says "XPASS" and fails,
   so you remember to remove the marker.
2. **A useless model** (`test_6_model.py::test_model_beats_baseline`): MAE 1.543 % vs. 1.519 % for "tomorrow = today".
   All code tests are green and the model is still worse than doing nothing. Only an ML test shows that.
3. **A flaky test** (`test_6_model.py::test_same_input_same_output`): with `==` it was red in 5 of 6 runs.
   The RandomForest has `n_jobs=-1`, its 200 trees are added up in parallel in a different order each time:
   `0.2162357686316852` vs. `0.21623576863168525`. Fixed with `pytest.approx`.

## In CI (GitHub Actions)

The model file and `.env` are not in git. So in CI: the 5 model tests are **skipped** (not failed), the 4 live tests
and the 4 LLM-judge tests are deselected, everything else runs. Result: `42 passed, 5 skipped, 1 xfailed`. Next week (deployment)
the workflow gets a `deploy` job that only runs when `test` is green.

## Exercises

1. **Required:** fix the bug from above in `lecture07_end_to_end/backend/app.py`. Run `pytest -k chaos`: what does
   pytest say now, and why? Remove the `xfail` marker.
2. **Recommended:** FMP answers a wrong API key with **HTTP 401** and `{"Error Message": "Invalid API KEY..."}`.
   Write a test in `test_8_chaos.py`: what does `/api/prices/AAPL` answer then? Does the message help the user fix it?
3. **Recommended:** add a test to `test_1_indicators.py` for the MACD with numbers you computed by hand
   (tip: use a short series and `ema(close, 3)`).
4. **Bonus:** the top of the pyramid is missing: an end-to-end test that starts backend and frontend and clicks
   "Predict" in a real browser (Playwright). Why do we have 0 of these and 48 of the others?
