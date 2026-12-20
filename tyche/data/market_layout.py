"""Canonical UTC layout for 5-minute Polymarket markets.

Folders are created only when source data is available; this avoids 864
empty directories and prevents unverified historical data from appearing real.
"""
from datetime import datetime, timedelta, timezone
from pathlib import Path

UTC = timezone.utc

def market_directory(root: str | Path, start: datetime) -> Path:
    """Return data/raw/YYYY-MM-DD/HH-MM-SS for an aligned UTC market start."""
    if start.tzinfo is None or start.utcoffset() != timedelta(0):
        raise ValueError("Market start must be UTC-aware")
    if start.second or start.microsecond or start.minute % 5:
        raise ValueError("Market start must align to a five-minute boundary")
    return Path(root) / start.strftime("%Y-%m-%d") / start.strftime("%H-%M-%S")

def market_starts(day: datetime):
    """Yield all 288 five-minute starts for a UTC calendar day."""
    if day.tzinfo is None or day.utcoffset() != timedelta(0):
        raise ValueError("Day must be UTC-aware")
    start = day.replace(hour=0, minute=0, second=0, microsecond=0)
    for i in range(288):
        yield start + timedelta(minutes=5 * i)
