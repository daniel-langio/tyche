"""Download actual normalized observations.csv from a private Google Drive folder.

A Google service account must have viewer access to the Tyche folder. This
does not transform raw trades or L2 snapshots into executable quotes.
"""
import argparse
import json
import os
from pathlib import Path

def sync(folder_id: str, destination: Path, date: str, count: int = 250) -> int:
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
    allowed = {f"btc-updown-5m-{midnight + i*300}" for i in range(count)}
    copied = 0
    for market in children(day["id"]):
        if market["name"] not in allowed:
            continue
        csv_file = next((x for x in children(market["id"]) if x["name"] == "observations.csv"), None)
        if csv_file is None:
            continue
        data = BytesIO()
        request = drive.files().get_media(fileId=csv_file["id"])
        downloader = MediaIoBaseDownload(data, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
        path = destination / date / market["name"] / "observations.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.getvalue())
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
