"""Download authentic PMData Bitcoin Up/Down 5m daily L2 bundles.

Usage: PMDATA_API_KEY=... python -m tyche.data.pmdata_download 2026-11-14
One full day costs 72 PMData quota units. No credentials are stored.
"""
import argparse
import os
from pathlib import Path
from urllib.request import Request, urlopen

def download_day(day: str, destination: str | Path = "data/downloads") -> Path:
    """Download a provider ZIP unchanged; never synthesize missing observations."""
    from datetime import date
    parsed = date.fromisoformat(day)
    key = os.environ.get("PMDATA_API_KEY")
    if not key:
        raise RuntimeError("Set PMDATA_API_KEY in the environment (do not commit it).")
    url = (
        f"https://api.pmdata.dev/v1/polymarket/l2/"
        f"{parsed:%Y/%m/%d}/btc-5m.zip"
    )
    target_dir = Path(destination)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"btc-5m-l2-{day}.zip"
    request = Request(url, headers={"api_key": key})
    with urlopen(request, timeout=120) as response:
        payload = response.read()
    if not payload.startswith(b"PK"):
        raise ValueError("Expected a ZIP archive from PMData")
    target.write_bytes(payload)
    return target

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", help="UTC date YYYY-MM-DD")
    parser.add_argument("--destination", default="data/downloads")
    args = parser.parse_args()
    print(download_day(args.day, args.destination))
