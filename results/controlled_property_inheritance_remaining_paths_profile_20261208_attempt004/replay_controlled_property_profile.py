#!/usr/bin/env python3
"""Independent integrity replay for profile-only route records (no labels)."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import resource
import time
from pathlib import Path

ANSWER_RE = re.compile(r"value_\d{2}")
KEY_FIELDS = ("world_id", "route", "cell", "query_id")


def read_rows(path: Path):
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"row {line_no} is not an object")
            if any(not isinstance(row.get(key), str) for key in KEY_FIELDS):
                raise ValueError(f"row {line_no} has invalid identifiers")
            rows.append(row)
    return rows


def keys(rows):
    result = []
    seen = set()
    for row in rows:
        key = tuple(row[name] for name in KEY_FIELDS)
        if key in seen:
            raise ValueError("duplicate route record key")
        seen.add(key)
        result.append(key)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expected", type=Path, required=True)
    parser.add_argument("--observed", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        parser.error(f"refusing to overwrite report: {args.report}")
    started_wall, started_cpu = time.perf_counter(), time.process_time()
    expected = read_rows(args.expected)
    observed = read_rows(args.observed)
    expected_keys = keys(expected)
    observed_keys = keys(observed)
    if expected_keys != observed_keys:
        raise ValueError("observed route keys/order differ from expected keys")
    for row in observed:
        if ANSWER_RE.fullmatch(row.get("output", "")) is None:
            raise ValueError("profile output is not a typed answer token")
    digest = hashlib.sha256()
    for row in observed:
        digest.update(json.dumps(row, sort_keys=True, separators=(",", ":")).encode())
        digest.update(b"\n")
    result = {
        "status": "PASS_PROFILE_INTEGRITY_ONLY",
        "records": len(observed),
        "sha256": digest.hexdigest(),
        "process_cpu_seconds": time.process_time() - started_cpu,
        "wall_seconds": time.perf_counter() - started_wall,
        "peak_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
        "gold_labels_loaded_or_compared": False,
        "accuracy_scored": False,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
