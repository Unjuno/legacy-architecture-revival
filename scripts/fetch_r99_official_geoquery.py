#!/usr/bin/env python3
"""Fetch only the three official UT Austin GeoQuery Prolog files.

This is a preflight data-access utility, not an experiment runner. The files
are explicitly linked from UT Austin's GeoQuery page, which states GPL 2.0.
Use a local output directory outside tracked Git paths.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen


SOURCES = {
    "geoqueries880": "ftp://ftp.cs.utexas.edu/pub/mooney/nl-ilp-data/geosystem/geoqueries880",
    "geobase": "ftp://ftp.cs.utexas.edu/pub/mooney/nl-ilp-data/geosystem/geobase",
    "geoquery": "ftp://ftp.cs.utexas.edu/pub/mooney/nl-ilp-data/geosystem/geoquery",
}
ALLOWED_HOST = "ftp.cs.utexas.edu"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, help="local, untracked directory")
    args = parser.parse_args()
    output_dir = Path(args.output_dir).expanduser().resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"output directory is not empty: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    records = []
    for name, url in SOURCES.items():
        if not url.startswith("ftp://") or url.split("/", 3)[2] != ALLOWED_HOST:
            raise ValueError(f"source is outside the exact approved host: {url}")
        destination = output_dir / name
        partial = output_dir / f"{name}.partial"
        try:
            with urlopen(url, timeout=45) as response:
                effective_url = response.geturl()
                if effective_url != url:
                    raise ValueError(f"unexpected source URL: {effective_url}")
                digest = hashlib.sha256()
                byte_count = 0
                with partial.open("xb") as stream:
                    while chunk := response.read(1024 * 1024):
                        stream.write(chunk)
                        digest.update(chunk)
                        byte_count += len(chunk)
            partial.replace(destination)
            records.append(
                {
                    "name": name,
                    "url": url,
                    "effective_url": effective_url,
                    "status": "FETCHED",
                    "bytes": byte_count,
                    "sha256": digest.hexdigest(),
                }
            )
        except Exception as exc:  # Preserve the attempt; never substitute a mirror.
            records.append(
                {
                    "name": name,
                    "url": url,
                    "status": "FAILED",
                    "error_type": type(exc).__name__,
                    "error": str(exc),
                    "partial_bytes": partial.stat().st_size if partial.exists() else 0,
                }
            )
            manifest = {
                "study_id": "R99_OFFICIAL_PROLOG_PREPAYLOAD_FETCH",
                "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                "python": sys.version,
                "platform": platform.platform(),
                "license_notice": "Official UT Austin GeoQuery page states GPL 2.0 for the named Prolog-format data files.",
                "scope": "local feasibility preflight only; no model training or scoring",
                "files": records,
            }
            (output_dir / "source_manifest.json").write_text(
                json.dumps(manifest, indent=2, sort_keys=True) + "\n"
            )
            print(json.dumps({"status": "PARTIAL_FAILURE", "failed": name, "output_dir": str(output_dir)}))
            return 2

    manifest = {
        "study_id": "R99_OFFICIAL_PROLOG_PREPAYLOAD_FETCH",
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "platform": platform.platform(),
        "license_notice": "Official UT Austin GeoQuery page states GPL 2.0 for the named Prolog-format data files.",
        "scope": "local feasibility preflight only; no model training or scoring",
        "files": records,
    }
    (output_dir / "source_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps({"status": "FETCHED", "files": len(records), "output_dir": str(output_dir)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
