"""Probability edge against executable prediction-market quotes."""
from ..data import Observation

def probability_edge(row: Observation, estimated_probability: float, min_edge: float = 0.02) -> int:
    """Compare estimated YES probability against bid and ask."""
    if not 0 <= estimated_probability <= 1 or min_edge < 0:
        raise ValueError("Invalid probability or edge")
    if estimated_probability > row.ask + min_edge:
        return 1
    if estimated_probability < row.bid - min_edge:
        return -1
    return 0
