"""Download and inspect WiC v1.0 archive metadata without opening ZIP members."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import urllib.request
import zipfile


URL = "https://pilehvar.github.io/wic/package/WiC_dataset.zip"
EXPECTED_BYTES = 275_984
DEST = Path("/tmp/legacy-wic-v1/WiC_dataset.zip")
EXPECTED_MEMBERS = {
    "README.txt", "train/", "train/train.data.txt", "train/train.gold.txt",
    "dev/", "dev/dev.data.txt", "dev/dev.gold.txt",
    "test/", "test/test.data.txt", "test/test.gold.txt",
}


def main():
    DEST.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(URL, method="GET")
    digest = hashlib.sha256()
    total = 0
    with urllib.request.urlopen(request, timeout=30) as response, DEST.open("wb") as out:
        status = response.status
        headers = dict(response.headers.items())
        while block := response.read(1024 * 1024):
            out.write(block)
            digest.update(block)
            total += len(block)
    if status != 200 or total != EXPECTED_BYTES:
        raise RuntimeError(f"unexpected package response: status={status}, bytes={total}")
    with zipfile.ZipFile(DEST) as archive:
        members = {item.filename: item.file_size for item in archive.infolist()}
        if set(members) != EXPECTED_MEMBERS:
            raise RuntimeError(f"unexpected ZIP member inventory: {sorted(members)}")
        # Deliberately do not open/read any member; test data and gold remain sealed.
    print(json.dumps({
        "status": "PASS_ARCHIVE_METADATA_ONLY",
        "source_url": URL,
        "http_status": status,
        "response_headers": {k: headers.get(k) for k in ("Content-Length", "ETag", "Last-Modified", "Content-Type")},
        "archive_bytes": total,
        "archive_sha256": digest.hexdigest(),
        "zip_members_metadata_only": members,
        "zip_members_opened": [],
        "license": "CC BY-NC 4.0, official WiC landing page",
        "archive_path": str(DEST),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
