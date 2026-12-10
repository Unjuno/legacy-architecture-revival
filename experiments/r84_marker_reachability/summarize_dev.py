#!/usr/bin/env python3
"""Descriptive post-gate dev breakdown; does not tune or change any gate."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dev", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, nargs=3, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    theories = [json.loads(line) for line in args.dev.read_text(encoding="utf-8").splitlines()]
    report = {"status": "EXPLORATORY_DESCRIPTIVE_ONLY", "purpose": "post-gate error localization; no model selection, tuning, or gate change", "dev_sha256": sha(args.dev), "seeds": {}, "stratum_counts": {}}
    for seed, prediction_path in zip((17, 29, 43), args.predictions):
        predictions = [json.loads(line) for line in prediction_path.read_text(encoding="utf-8").splitlines()]
        if len(predictions) != sum(len(group) for t in theories for group in t["queries_by_stratum"].values()):
            raise ValueError(f"prediction count mismatch for seed {seed}")
        i = 0; by_stratum = {}; total_correct = total = 0
        for theory in theories:
            for stratum in sorted(theory["queries_by_stratum"]):
                for query in theory["queries_by_stratum"][stratum]:
                    row = predictions[i]; i += 1
                    if row.get("query_id") != query["query_id"] or row.get("theory_id") != theory["theory_id"]:
                        raise ValueError(f"prediction ordering mismatch at row {i-1}")
                    cell = by_stratum.setdefault(stratum, {"correct": 0, "total": 0})
                    cell["correct"] += int(row["prediction"] == query["label"]); cell["total"] += 1
                    total_correct += int(row["prediction"] == query["label"]); total += 1
        for cell in by_stratum.values(): cell["accuracy"] = cell["correct"] / cell["total"]
        report["seeds"][str(seed)] = {"prediction_sha256": sha(prediction_path), "correct": total_correct, "total": total, "accuracy": total_correct / total, "by_stratum": by_stratum}
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
