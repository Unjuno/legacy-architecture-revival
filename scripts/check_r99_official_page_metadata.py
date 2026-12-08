#!/usr/bin/env python3
"""Check only the official GeoQuery metadata page for route changes.

This script never follows dataset links and never requests corpus payloads.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import platform
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

URL = "https://www.cs.utexas.edu/~ml/nldata/geoquery.html"
EXPECTED_HOST = "www.cs.utexas.edu"
KNOWN_PAGE_SHA256 = "ea81ac29433bf7088ff2a8e90a1dfe387b2d6f6eed4c8301753a6338db8ee991"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    request = urllib.request.Request(
        URL, headers={"User-Agent": "Legacy-Architecture-Revival-source-metadata-audit/1.0"}
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        final_url = response.geturl()
        body = response.read()
        status = response.status
        content_type = response.headers.get("Content-Type")
    if urllib.parse.urlparse(final_url).hostname != EXPECTED_HOST:
        raise RuntimeError(f"official page redirected to unexpected host: {final_url}")
    text = body.decode("utf-8", "replace")
    links = re.findall(r'href=["\']([^"\']+)["\']', text, flags=re.IGNORECASE)
    ftp_links = [link for link in links if link.lower().startswith("ftp://")]
    checker_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report = {
        "checker_sha256": checker_hash,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "requested_url": URL,
        "final_url": final_url,
        "http_status": status,
        "content_type": content_type,
        "page_bytes": len(body),
        "page_sha256": hashlib.sha256(body).hexdigest(),
        "matches_previously_recorded_page_hash": hashlib.sha256(body).hexdigest() == KNOWN_PAGE_SHA256,
        "gpl_2_0_notice_present": "gpl-2.0" in text.lower(),
        "official_ftp_links_listed": ftp_links,
        "corpus_payload_requested": False,
        "environment": {"python": sys.version.split()[0], "platform": platform.platform()},
    }
    if args.output.exists():
        raise FileExistsError(f"refusing to overwrite an existing report: {args.output}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
