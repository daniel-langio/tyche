"""Contract tests for real historical market data; no synthetic prices are used."""
import csv
from pathlib import Path
import pytest
from tyche.data.historical import load_market_csv
from tyche.backtests import backtest

ROOT = Path(__file__).resolve().parents[1] / "datasets" / "polymarket"

def test_loader_rejects_missing_fields(tmp_path):
    path = tmp_path / "invalid.csv"
    path.write_text("timestamp_ms,btc_price\\n1,100\\n", encoding="utf-8")
    with pytest.raises(ValueError, match="CSV must include"):
        load_market_csv(path)

def test_loader_rejects_nonmonotonic_quotes(tmp_path):
    path = tmp_path / "unordered.csv"
    path.write_text(
        "timestamp_ms,btc_price,market_probability,bid,ask\\n"
        "2,100,0.5,0.4,0.6\\n1,101,0.5,0.4,0.6\\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="timestamps must increase"):
        load_market_csv(path)

@pytest.mark.parametrize("regime", ["bear", "flat", "bull"])
def test_historical_market_backtest(regime):
    """Run only when verified historical datasets have been committed."""
    paths = sorted((ROOT / regime).glob("*.csv"))
    if not paths:
        pytest.skip(f"No verified historical {regime} market data committed yet")
    for path in paths:
        rows = load_market_csv(path)
        assert all(0 <= r.bid <= r.ask <= 1 for r in rows)
        assert isinstance(backtest(rows, lambda history: 0), float)
