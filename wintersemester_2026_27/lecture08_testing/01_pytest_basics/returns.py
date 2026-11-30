"""The code under test: two tiny functions from the Stock App."""


def pct_change(old, new):
    """Change from old to new in percent. 100 -> 102 gives 2.0."""
    if old == 0:
        raise ValueError("old price must not be 0")
    return (new / old - 1) * 100


def daily_returns(closes):
    """List of closes, oldest first -> list of daily returns in %, one shorter than the input."""
    return [pct_change(a, b) for a, b in zip(closes, closes[1:])]
