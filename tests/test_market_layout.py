from datetime import datetime, timezone
import pytest
from tyche.data.market_layout import market_directory, market_starts

def test_288_utc_markets_per_day():
    starts = list(market_starts(datetime(2026, 11, 14, tzinfo=timezone.utc)))
    assert len(starts) == 288
    assert starts[0].isoformat() == "2026-11-14T00:00:00+00:00"
    assert starts[-1].isoformat() == "2026-11-14T23:55:00+00:00"

def test_market_directory():
    start = datetime(2026, 11, 14, 12, 35, tzinfo=timezone.utc)
    assert str(market_directory("data/raw", start)) == "data/raw/2026-11-14/12-35-00"

def test_rejects_misaligned_market():
    with pytest.raises(ValueError):
        market_directory("data/raw", datetime(2026, 11, 14, 12, 36, tzinfo=timezone.utc))
