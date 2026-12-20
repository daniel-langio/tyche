"""Seven experimental strategies, each in its own Python module."""
from .momentum import momentum
from .mean_reversion import mean_reversion
from .probability import probability_edge
from .order_book import order_book_imbalance
from .latency import latency_edge
from .machine_learning import ml_signal
from .trend_following import trend_following, TrendFollowing

__all__ = ["momentum", "mean_reversion", "probability_edge", "order_book_imbalance", "latency_edge", "ml_signal", "trend_following", "TrendFollowing"]
