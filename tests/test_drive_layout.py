"""Validate Drive-synced raw markets: data/raw/<day>/btc-updown-5m-<epoch>/. Skips when absent."""
import csv
import json
from pathlib import Path
import pytest

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
MARKETS = sorted(RAW.glob("*/btc-updown-5m-*"))
HEADERS = {
    "bitcoin.csv": ["timestamp", "btc_price", "exchange"],
    "polymarket_trades.csv": ["market_slug", "timestamp", "local_timestamp", "event_type",
                              "outcome", "price", "size", "side", "trade_id"],
}

@pytest.mark.skipif(not MARKETS, reason="No Drive history synced into data/raw")
@pytest.mark.parametrize("market", MARKETS, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_market_files(market):
    missing = [n for n in (*HEADERS, "polymarket_orderbook.csv", "metadata.json")
               if not (market / n).is_file()]
    if missing:
        pytest.skip(f"incomplete market, missing {missing}")
    for name, expected in HEADERS.items():
        with (market / name).open(newline="") as f:
            assert next(csv.reader(f)) == expected
    with (market / "polymarket_orderbook.csv").open(newline="") as f:
        header = next(csv.reader(f))
    assert {"market_slug", "timestamp", "best_bid", "best_ask"} <= set(header)
    assert json.loads((market / "metadata.json").read_text())["market_slug"] == market.name
