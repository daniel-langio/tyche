"""Download actual normalized observations.csv from a private Google Drive folder.

A Google service account must have viewer access to the Tyche folder. This
does not transform raw trades or L2 snapshots into executable quotes.
"""
import argparse
import json
import os
from pathlib import Path
from .normalize import normalize

def iter_markets(folder_id: str, date: str, count: int = 250):
    """Yield (market_name, observations_csv_text) in chronological order, one download at a time."""
    from datetime import datetime, timezone
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseDownload
    from io import BytesIO
    credentials = service_account.Credentials.from_service_account_info(
        json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"]),
        scopes=["https://www.googleapis.com/auth/drive.readonly"])
    drive = build("drive", "v3", credentials=credentials, cache_discovery=False)
    def children(parent):
        token = None
        while True:
            response = drive.files().list(
                q=f"'{parent}' in parents and trashed = false",
                fields="nextPageToken,files(id,name,mimeType)",
                pageSize=1000, pageToken=token).execute()
            yield from response.get("files", [])
            token = response.get("nextPageToken")
            if not token:
                break
    root = {x["name"]: x for x in children(folder_id)}
    if "data" in root:
        raw = {x["name"]: x for x in children(root["data"]["id"])}.get("raw")
    else:
        raw = root.get("raw")
    if raw is None:
        raise RuntimeError("Expected Tyche/data/raw in Google Drive")
    day = {x["name"]: x for x in children(raw["id"])}.get(date)
    if day is None:
        raise RuntimeError(f"Missing Drive day {date}")
    midnight = int(datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    markets = {x["name"]: x for x in children(day["id"])}
    for i in range(count):
        market = markets.get(f"btc-updown-5m-{midnight + i*300}")
        if market is None:
            continue
        files = {x["name"]: x for x in children(market["id"])}
        def read(name):
            data = BytesIO()
            downloader = MediaIoBaseDownload(data, drive.files().get_media(fileId=files[name]["id"]))
            done = False
            while not done:
                _, done = downloader.next_chunk()
            return data.getvalue().decode("utf-8")
        if "observations.csv" in files:
            text = read("observations.csv")
        elif {"bitcoin.csv", "polymarket_orderbook.csv"} <= files.keys():
            text = normalize(read("bitcoin.csv"), read("polymarket_orderbook.csv"))
        else:
            continue
        yield market["name"], text

def iter_local_markets(root: Path, date: str, count: int = 288):
    """Same as iter_markets, but from observations.csv files already synced under `root` (no credentials)."""
    from datetime import datetime, timezone
    midnight = int(datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    for i in range(count):
        name = f"btc-updown-5m-{midnight + i * 300}"
        path = Path(root) / date / name / "observations.csv"
        if path.is_file():
            yield name, path.read_text(encoding="utf-8")

def sync(folder_id: str, destination: Path, date: str, count: int = 250) -> int:
    copied = 0
    for name, text in iter_markets(folder_id, date, count):
        path = destination / date / name / "observations.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        copied += 1
    print(f"Downloaded {copied}/{count} normalized CSV files")
    return copied


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder-id", required=True)
    parser.add_argument("--date", default="2026-11-04")
    parser.add_argument("--count", type=int, default=250)
    parser.add_argument("--destination", type=Path, default=Path("data/raw"))
    args = parser.parse_args()
    sync(args.folder_id, args.destination, args.date, args.count)

if __name__ == "__main__":
    main()
