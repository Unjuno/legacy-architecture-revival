#!/usr/bin/env python3
"""Probe the documented Tatoeba sentence endpoint without emitting sentence text."""
from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


OPENAPI_URL = "https://downloads.tatoeba.org/api/openapi-unstable.json"
API_ROOT = "https://api.tatoeba.org/unstable/sentences/"
ALLOWED_FIELDS = {"id", "lang", "license", "owner", "is_unapproved"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sentence-id", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    request = urllib.request.Request(API_ROOT + str(args.sentence_id), headers={"User-Agent": "legacy-architecture-revival-research/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        status = response.status
        payload = json.loads(response.read())
    with urllib.request.urlopen(OPENAPI_URL, timeout=30) as response:
        openapi = response.read()
    record = payload.get("data", {})
    related_fields = sorted(key for key, value in record.items() if "translat" in key.lower() or "related" in key.lower())
    emitted = {key: record[key] for key in sorted(ALLOWED_FIELDS) if key in record}
    result = {
        "protocol": "R89 amendment 003; one-record endpoint contract probe; sentence text discarded",
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "request_status": status,
        "requested_sentence_id": args.sentence_id,
        "returned_sentence_id_matches_request": record.get("id") == args.sentence_id,
        "openapi_url": OPENAPI_URL,
        "openapi_sha256": hashlib.sha256(openapi).hexdigest(),
        "response_data_field_names": sorted(record),
        "returned_related_or_translation_field_names": related_fields,
        "allowlisted_metadata": emitted,
        "raw_text_written": False,
        "decision": "FAIL_OR_UNCERTAIN" if not related_fields else "CONTRACT_FIELDS_PRESENT_REQUIRES_FULL_AUDIT",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "allowlisted_metadata"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
