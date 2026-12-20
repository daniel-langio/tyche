"""Top-of-book volume imbalance signal."""

def order_book_imbalance(bid_size: float, ask_size: float, threshold: float = 0.2) -> int:
    """Compute directional imbalance; real order-book depth is required."""
    if min(bid_size, ask_size, threshold) < 0:
        raise ValueError("Sizes and threshold must be nonnegative")
    total = bid_size + ask_size
    if total == 0:
        return 0
    score = (bid_size - ask_size) / total
    return (score > threshold) - (score < -threshold)
