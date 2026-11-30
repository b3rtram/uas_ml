"""Step 1 · assert WITHOUT pytest. It is plain Python, not a pytest feature.

Run:   python step1_plain_assert.py
Then:  python -O step1_plain_assert.py     (-O removes every assert: the program runs through!)
"""

price_old = 100
price_new = 150

change = (price_new / price_old - 1) * 100      # 150 / 100 = 1.5 -> 0.5 -> 50.0
print("change:", change)

assert change == 50.0                            # True  -> nothing happens, the program goes on
print("first assert passed")

assert change == 40.0, f"expected 40.0, got {change}"   # False -> AssertionError, the program stops HERE
print("never printed (unless you run with -O)")

# C comparison: assert() from <assert.h> calls abort() -> the whole program dies.
# Python: assert raises an AssertionError -> the program dies too, unless someone catches it.
# pytest is exactly that 'someone': it catches the error, marks ONE test red and runs the next one (step 2).
