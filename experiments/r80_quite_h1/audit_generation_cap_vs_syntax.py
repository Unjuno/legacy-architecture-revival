#!/usr/bin/env python3
"""Posthoc aggregate audit of saved R80 development generations.

Reads only the already-opened six-seed HAILFINDER development predictions.
It writes aggregate counts; no example text or identifiers are copied out.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path

from problog import get_evaluatable
from problog.program import PrologString


CAP_WITH_DECODER_START = 257  # max_new_tokens=256 plus T5 decoder start token


def parse_status(text: str) -> str:
    try:
        get_evaluatable().create_from(PrologString(text))
    except Exception as exc:  # preserve only class, not source-bearing message
        return type(exc).__name__
    return "PARSED"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    source = args.run_dir / "predictions_all_six.jsonl"
    grouped: dict[tuple[str, int, str], list[dict]] = collections.defaultdict(list)
    for line in source.read_text().splitlines():
        row = json.loads(line)
        grouped[(row["method"], row["seed"], row["kind"])].append(row)

    cells = []
    for (method, seed, kind), rows in sorted(grouped.items()):
        parser_counts = collections.Counter()
        cap_parser = collections.Counter()
        uncapped_parser = collections.Counter()
        for row in rows:
            status = parse_status(row["predicted_target"])
            hit_cap = row["output_tokens"] >= CAP_WITH_DECODER_START
            parser_counts[status] += 1
            (cap_parser if hit_cap else uncapped_parser)[status] += 1
        cells.append({
            "method": method,
            "seed": seed,
            "kind": kind,
            "rows": len(rows),
            "at_generation_limit": sum(r["output_tokens"] >= CAP_WITH_DECODER_START for r in rows),
            "below_generation_limit": sum(r["output_tokens"] < CAP_WITH_DECODER_START for r in rows),
            "parser_status_counts": dict(sorted(parser_counts.items())),
            "at_limit_parser_status_counts": dict(sorted(cap_parser.items())),
            "below_limit_parser_status_counts": dict(sorted(uncapped_parser.items())),
        })
    report = {
        "status": "POSTHOC_DEVELOPMENT_DIAGNOSTIC",
        "source_file": source.name,
        "source_sha256": sha(source),
        "prediction_rows": sum(len(v) for v in grouped.values()),
        "max_new_tokens": 256,
        "cap_interpretation": "output sequence length >=257 includes T5 decoder-start token plus the configured 256 generated-token allowance; reaching this length does not prove EOS was absent because token IDs were not retained",
        "scope": "already-opened HAILFINDER development predictions only; no refit, tuning, or confirmation access",
        "cells": cells,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "prediction_rows": report["prediction_rows"],
                      "cells": cells, "output_sha256": sha(args.out)}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
