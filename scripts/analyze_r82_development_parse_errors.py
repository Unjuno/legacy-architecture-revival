#!/usr/bin/env python3
"""Post-hoc count R82 seed-17 typed-record parse failures.

Reads saved predictions only. It does not reparse, repair, rerank, or rescore
outputs and must not be used to tune the opened development split.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyze(path: Path) -> dict:
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    errors = [row for row in rows if row.get("record_parse_status") != "valid"]
    by_error = Counter(row.get("record_parse_error", "MISSING_ERROR") for row in errors)
    by_kind = Counter(row.get("kind", "MISSING_KIND") for row in errors)
    by_cell: dict[str, dict[str, int]] = defaultdict(dict)
    cell_counts: dict[str, Counter] = defaultdict(Counter)
    for row in errors:
        cell = f"{row.get('alias_stratum')}__{row.get('template_stratum')}"
        error = row.get("record_parse_error", "MISSING_ERROR")
        cell_counts[cell][error] += 1
    for cell, counts in cell_counts.items():
        by_cell[cell] = dict(sorted(counts.items()))
    return {
        "status": "POSTHOC_DESCRIPTIVE_FAILURE_CLASSIFICATION",
        "input_path": str(path),
        "input_sha256": sha(path),
        "analyzer_sha256": sha(Path(__file__)),
        "prediction_rows": len(rows),
        "valid_record_rows": len(rows) - len(errors),
        "invalid_record_rows": len(errors),
        "invalid_by_kind": dict(sorted(by_kind.items())),
        "invalid_by_exact_parser_error": dict(sorted(by_error.items())),
        "invalid_by_alias_x_template_stratum": dict(sorted(by_cell.items())),
        "scope_limit": "Counts the frozen runner's saved parser outcomes. No output was repaired/reordered, no ProbLog route was rerun, and no hypothetical validity or accuracy was estimated. This does not revise the frozen FAIL_ADEQUACY result or permit use of the opened development set for tuning or confirmation.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    path = args.predictions if args.predictions.is_absolute() else Path.cwd() / args.predictions
    print(json.dumps(analyze(path), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
