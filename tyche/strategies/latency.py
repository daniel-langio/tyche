"""Quote-discrepancy proxy, not actual network latency measurement."""

def latency_edge(reference_probability: float, market_bid: float, market_ask: float, buffer: float = 0.02) -> int:
    """Compare reference probability to market quotes."""
    if not 0 <= reference_probability <= 1 or not 0 <= market_bid <= market_ask <= 1 or buffer < 0:
        raise ValueError("Invalid quotes")
    return (reference_probability > market_ask + buffer) - (reference_probability < market_bid - buffer)
