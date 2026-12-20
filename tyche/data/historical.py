"""Validated CSV ingestion for historical Polymarket Bitcoin Up/Down observations.

One CSV represents one five-minute market. Rows must be chronological and
contain executable YES bid/ask quotes alongside a contemporaneous BTC price.
This module never fabricates missing quotes or forward-fills observations.
"""
import csv
from pathlib import Path
from .observations import Observation

REQUIRED = ("timestamp_ms", "btc_price", "market_probability", "bid", "ask")

def load_market_csv(path: str | Path) -> list[Observation]:
    """Read a market CSV, rejecting missing fields and out-of-order timestamps."""
    with Path(path).open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or any(k not in reader.fieldnames for k in REQUIRED):
            raise ValueError(f"CSV must include {', '.join(REQUIRED)}")
        rows = []
        for line, record in enumerate(reader, start=2):
            try:
                observation = Observation(
                    timestamp_ms=int(record["timestamp_ms"]),
                    btc_price=float(record["btc_price"]),
                    market_probability=float(record["market_probability"]),
                    bid=float(record["bid"]),
                    ask=float(record["ask"]),
                )
            except (ValueError, TypeError, KeyError) as exc:
                raise ValueError(f"Invalid observation at CSV line {line}") from exc
            if rows and observation.timestamp_ms <= rows[-1].timestamp_ms:
                raise ValueError(f"CSV timestamps must increase (line {line})")
            rows.append(observation)
    if not rows:
        raise ValueError("Market CSV is empty")
    return rows
