"""Step 2 · assert inside pytest.  Run:  pytest test_step2_assert.py -v

A test function PASSES if it runs to the end without an exception.
It FAILS at the first assert that is False: the rest of THIS function is skipped, the other tests still run.
To see red output, run:  pytest demo_red.py -k assert
"""


def test_true_assert_does_nothing():
    assert 2 + 3 == 5                              # True -> go on
    assert 2 * 3 == 6                              # True -> go on, end of function -> PASSED


# assert takes ANY expression that is True or False. The ones you will use most:

def test_compare_numbers():
    close = 232.1
    assert close > 0
    assert 100 <= close <= 1000                    # chained, like in maths


def test_compare_strings():
    symbol = "aapl".upper()
    assert symbol == "AAPL"
    assert symbol.isalpha()


def test_membership():
    columns = ["date", "open", "close", "volume"]
    assert "close" in columns
    assert "price" not in columns                  # FMP calls it 'price', the app renames it to 'close'


def test_none_and_types():
    result = {"symbol": "AAPL", "return_pct": 0.5}
    assert result is not None                      # 'is' for None, not ==
    assert isinstance(result["return_pct"], float)


def test_whole_lists_and_dicts():
    # == compares element by element: no loop needed
    assert [1, 2, 3] == [1, 2, 3]
    assert {"symbol": "AAPL", "days": 3} == {"days": 3, "symbol": "AAPL"}   # dict order does not matter


def test_lengths():
    closes = [100, 102, 101, 105]
    returns = [b / a - 1 for a, b in zip(closes, closes[1:])]
    assert len(returns) == len(closes) - 1         # 4 prices -> 3 returns


def test_assert_with_message():
    rsi = 63.2
    # the text after the comma is shown only if the assert fails: say what was expected and why
    assert 0 <= rsi <= 100, f"RSI must be between 0 and 100, got {rsi}"
