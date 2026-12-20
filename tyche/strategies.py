"""Exploratory signals; not investment recommendations or live orders.

All signals use only the supplied current and historical observations.
A signal of +1 means hypothetical long YES; -1 means exit/avoid YES.
"""
from collections.abc import Sequence
from .data import Observation


def momentum(rows: Sequence[Observation], lookback: int = 5) -> int:
    """Bitcoin momentum direction over the last lookback observations."""
    if lookback < 1:
        raise ValueError("lookback must be positive")
    if len(rows) <= lookback:
        return 0
    delta = rows[-1].btc_price - rows[-1 - lookback].btc_price
    return (delta > 0) - (delta < 0)


def mean_reversion(rows: Sequence[Observation], window: int = 10) -> int:
    """Contrarian signal based on current Bitcoin price versus trailing mean."""
    if window < 2:
        raise ValueError("window must be >= 2")
    if len(rows) < window:
        return 0
    mean = sum(r.btc_price for r in rows[-window:]) / window
    return (rows[-1].btc_price < mean) - (rows[-1].btc_price > mean)


def probability_edge(row: Observation, estimated_probability: float, min_edge: float = 0.02) -> int:
    """Compare an externally estimated YES probability with executable quotes."""
    if not 0 <= estimated_probability <= 1 or min_edge < 0:
        raise ValueError("Invalid probability or edge")
    if estimated_probability > row.ask + min_edge:
        return 1
    if estimated_probability < row.bid - min_edge:
        return -1
    return 0


def order_book_imbalance(bid_size: float, ask_size: float, threshold: float = 0.2) -> int:
    """Top-of-book size imbalance; requires real depth data."""
    if min(bid_size, ask_size, threshold) < 0:
        raise ValueError("Sizes and threshold must be nonnegative")
    total = bid_size + ask_size
    if total == 0:
        return 0
    score = (bid_size - ask_size) / total
    return (score > threshold) - (score < -threshold)


def latency_edge(reference_probability: float, market_bid: float, market_ask: float, buffer: float = 0.02) -> int:
    """Quote discrepancy proxy; does NOT measure actual network latency."""
    if not 0 <= reference_probability <= 1 or not 0 <= market_bid <= market_ask <= 1 or buffer < 0:
        raise ValueError("Invalid quotes")
    return (reference_probability > market_ask + buffer) - (reference_probability < market_bid - buffer)


def ml_signal(predicted_probability: float, market_bid: float, market_ask: float, buffer: float = 0.02) -> int:
    """Inference adapter only: model training and validation are not implemented."""
    return latency_edge(predicted_probability, market_bid, market_ask, buffer)
