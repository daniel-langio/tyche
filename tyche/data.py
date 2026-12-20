"""Common timestamped observations for Bitcoin and Polymarket.

The prototype deliberately accepts normalized data rather than silently
assuming that exchange quotes and Polymarket prices are synchronized.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Observation:
    timestamp_ms: int
    btc_price: float
    market_probability: float
    bid: float
    ask: float

    def __post_init__(self) -> None:
        if self.timestamp_ms < 0 or self.btc_price <= 0:
            raise ValueError("Invalid timestamp or Bitcoin price")
        if not 0 <= self.bid <= self.ask <= 1:
            raise ValueError("Invalid prediction-market bid/ask")
        if not 0 <= self.market_probability <= 1:
            raise ValueError("Probability must be between 0 and 1")
