"""Bitcoin price mean-reversion signal."""
from collections.abc import Sequence
from ..data import Observation

def mean_reversion(rows: Sequence[Observation], window: int = 10) -> int:
    """Contrarian signal relative to trailing average."""
    if window < 2:
        raise ValueError("window must be >= 2")
    if len(rows) < window:
        return 0
    mean = sum(r.btc_price for r in rows[-window:]) / window
    return (rows[-1].btc_price < mean) - (rows[-1].btc_price > mean)
