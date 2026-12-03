#!/usr/bin/env python3
"""Verify the archived R1 synthetic relation-task v2 run."""
import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_minimal.relation_task_v2 import summarize_metrics  # noqa: E402


def verify(run_dir):
    checksums = {}
    for line in (run_dir / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        checksums[name.strip()] = digest
    for name, digest in checksums.items():
        actual = hashlib.sha256((run_dir / name).read_bytes()).hexdigest()
        if actual != digest:
            raise AssertionError(f"checksum mismatch: {name}")

    rows = json.loads((run_dir / "metrics.json").read_text())
    summary = json.loads((run_dir / "summary.json").read_text())
    manifest = json.loads((run_dir / "manifest.json").read_text())
    if len(rows) != 1620 or manifest["base_graphs"] != 810:
        raise AssertionError("unexpected prediction/base graph count")
    pairs = defaultdict(dict)
    for row in rows:
        if not row["graph_edges"] or not row["origins"] or "candidate_suggestions" not in row:
            raise AssertionError("raw graph, origins, or candidate suggestions missing")
        pairs[(row["seed"], row["example_index"])][row["system"]] = row
    if len(pairs) != 810 or any(set(pair) != {"oracle", "degraded"} for pair in pairs.values()):
        raise AssertionError("paired prediction set is incomplete")
    for seed in (111, 222, 333):
        for label in ("positive", "N1_near_miss", "N2_disjoint"):
            for prefix_d in range(3):
                for suffix_d in range(3):
                    n = sum(
                        row["system"] == "oracle" and row["seed"] == seed and row["class"] == label
                        and row["prefix_d"] == prefix_d and row["suffix_d"] == suffix_d
                        for row in rows
                    )
                    if n != 10:
                        raise AssertionError(f"wrong stratum size: {seed}/{label}/{prefix_d}/{suffix_d}={n}")
    if not all(pair["oracle"]["correct"] for pair in pairs.values()):
        raise AssertionError("oracle system has incorrect examples")
    recomputed = summarize_metrics(rows)
    if recomputed != summary:
        raise AssertionError("summary does not match raw predictions")
    print("PASS: checksums, 1,620 rows, 810 pairs, 81 strata, oracle labels, and summary")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run_dir", nargs="?", default="results/faustus_representation_pilot/relation_task_v2_20261203")
    args = parser.parse_args()
    verify((ROOT / args.run_dir).resolve())


if __name__ == "__main__":
    main()
