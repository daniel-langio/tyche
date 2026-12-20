"""Google Drive transfer of PMData archives (replaces GitHub artifact storage).

Env: GOOGLE_SERVICE_ACCOUNT_JSON (service-account key JSON), GDRIVE_FOLDER_ID
(folder shared with the service account).
Usage: python -m tyche.data.gdrive upload data/downloads/*.zip
       python -m tyche.data.gdrive download data/raw
"""
import json
import os
import sys
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload

def _service():
    info = json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"])
    creds = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/drive"])
    return build("drive", "v3", credentials=creds, cache_discovery=False)

def upload(paths, folder_id=None):
    drive, folder = _service(), folder_id or os.environ["GDRIVE_FOLDER_ID"]
    for p in map(Path, paths):
        meta = {"name": p.name, "parents": [folder]}
        drive.files().create(body=meta, media_body=MediaFileUpload(str(p)), fields="id",
                             supportsAllDrives=True).execute()
        print("uploaded", p.name)

def download(destination="data/raw", folder_id=None):
    """Mirror the Drive folder tree (e.g. Tyche/data/raw) into destination."""
    drive = _service()
    def walk(folder, dest):
        dest.mkdir(parents=True, exist_ok=True)
        q = f"'{folder}' in parents and trashed=false"
        page = None
        while True:
            r = drive.files().list(q=q, fields="nextPageToken,files(id,name,mimeType)", pageSize=1000,
                                   pageToken=page, supportsAllDrives=True,
                                   includeItemsFromAllDrives=True).execute()
            for f in r["files"]:
                if f["mimeType"] == "application/vnd.google-apps.folder":
                    walk(f["id"], dest / f["name"])
                elif not f["mimeType"].startswith("application/vnd.google-apps"):
                    with open(dest / f["name"], "wb") as out:
                        dl = MediaIoBaseDownload(out, drive.files().get_media(fileId=f["id"], supportsAllDrives=True))
                        while not dl.next_chunk()[1]:
                            pass
            page = r.get("nextPageToken")
            if not page:
                break
    walk(folder_id or os.environ["GDRIVE_FOLDER_ID"], Path(destination))

if __name__ == "__main__":
    cmd, *rest = sys.argv[1:]
    upload(rest) if cmd == "upload" else download(*rest)
