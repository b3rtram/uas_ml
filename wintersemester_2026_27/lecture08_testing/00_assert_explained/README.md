# 00 · assert, approx, raises: step by step

Before `01_pytest_basics`: the tools every test uses, without any Stock App code.

| file | run | shows |
|---|---|---|
| `step1_plain_assert.py` | `python step1_plain_assert.py` | `assert` is plain Python: False → `AssertionError` → the program stops. Then `python -O ...`: all asserts are gone |
| `test_step2_assert.py` | `pytest test_step2_assert.py -v` | pytest catches the error: **one** test red, the others keep running. Numbers, strings, `in`, `is None`, lists, dicts, message |
| `test_step3_approx.py` | `pytest test_step3_approx.py -v` | `0.1 + 0.2 != 0.3`; `approx` with default tolerance computed by hand; `abs=`, `rel=`, near zero |
| `test_step4_raises.py` | `pytest test_step4_raises.py -v` | the test passes **when** an error happens; `match=`; look at the error |
| `test_step5_mock.py` | `pytest test_step5_mock.py -v` | replace the web API by a fake: fixed answer, check the request, simulate timeout / HTTP 401, `Mock`, cleanup |
| `demo_red.py` | `pytest demo_red.py` | 10 tests that fail on purpose: what pytest prints when it is red |

`pytest -v` in this folder: 29 passed. `demo_red.py` is not collected (no `test_` prefix), so CI stays green.

## The approx tolerance, by hand

Default: `rel=1e-6`, `abs=1e-12`. pytest uses the larger one: `tolerance = max(1e-6 · |expected|, 1e-12)`

| expected | tolerance | equal range |
|---|---|---|
| 0.3 | 3e-7 | 0.2999997 … 0.3000003 |
| 10.0 | 1e-5 | 9.99999 … 10.00001 |
| 0.0 | 1e-12 | only abs is left: relative to 0 is 0 |

So `0.3000002 == approx(0.3)` is True, `0.3000004 == approx(0.3)` is False (`demo_red.py` prints `0.3 ± 3.0e-07`).
