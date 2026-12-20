"""ML inference adapter; training and validation are not implemented."""
from .latency import latency_edge

def ml_signal(predicted_probability: float, market_bid: float, market_ask: float, buffer: float = 0.02) -> int:
    """Convert externally predicted probability to a hypothetical signal."""
    return latency_edge(predicted_probability, market_bid, market_ask, buffer)
