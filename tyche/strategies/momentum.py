"""Bitcoin price momentum signal."""
from collections.abc import Sequence
from ..data import Observation

def momentum(rows: Sequence[Observation], lookback: int = 5) -> int:
    """Direction of Bitcoin price change over lookback observations."""
    if lookback < 1:
        raise ValueError("lookback must be positive")
    if len(rows) <= lookback:
        return 0
    delta = rows[-1].btc_price - rows[-1 - lookback].btc_price
    return (delta > 0) - (delta < 0)
