#!/usr/bin/env python3
"""Verify the archived secondary BFS/search comparison."""
import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_minimal.bfs_baseline_v2 import (  # noqa: E402
    INPUT_SHA256,
    exhaustive_bounded_walks,
    load_graph,
    marker_endpoints,
    regex_bfs,
    summarize,
)


def verify(outdir):
    hashes = {}
    for line in (outdir / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        hashes[name.strip()] = digest
    for name, expected in hashes.items():
        actual = hashlib.sha256((outdir / name).read_bytes()).hexdigest()
        if actual != expected:
            raise AssertionError(f"checksum mismatch: {name}")

    input_path = ROOT / "results/faustus_representation_pilot/relation_task_v2_20261203/metrics.json"
    raw_bytes = input_path.read_bytes()
    if hashlib.sha256(raw_bytes).hexdigest() != INPUT_SHA256:
        raise AssertionError("underlying R1 raw-data hash mismatch")
    source_rows = json.loads(raw_bytes)
    source = {(row["seed"], row["example_index"], row["system"]): row for row in source_rows}
    rows = json.loads((outdir / "metrics.json").read_text())
    summary = json.loads((outdir / "summary.json").read_text())
    if len(rows) != 1620:
        raise AssertionError("unexpected secondary-analysis row count")
    caps = 0
    for row in rows:
        key = (row["seed"], row["example_index"], row["source_system"])
        base = source[key]
        graph, nodes = load_graph(base["graph_edges"])
        origins = base["origins"]
        caps_here = False
        exhaustive_union = {}
        bfs_union = {}
        for marker, origin in origins.items():
            all_ends, all_stats = exhaustive_bounded_walks(graph, nodes, origin)
            bfs_ends, bfs_stats = regex_bfs(graph, origin)
            exhaustive_union[marker] = all_ends
            bfs_union[marker] = bfs_ends
            saved = row["method_records"][marker]
            if sorted(all_ends) != saved["exhaustive_endpoints"] or all_stats != saved["exhaustive_work"]:
                raise AssertionError(f"exhaustive output mismatch at {key}/{marker}")
            if sorted(bfs_ends) != saved["bfs_endpoints"] or bfs_stats != saved["bfs_work"]:
                raise AssertionError(f"BFS output mismatch at {key}/{marker}")
            caps_here |= all_stats["capped"]
        mark_ends, mark_stats = marker_endpoints(graph, origins)
        if mark_stats != row["marker_stats"]:
            raise AssertionError(f"marker work mismatch at {key}")
        if any(sorted(mark_ends[m]) != row["method_records"]["marker"][m] for m in origins):
            raise AssertionError(f"marker endpoint mismatch at {key}")
        if caps_here != (not row["exhaustive_complete"]):
            raise AssertionError(f"exhaustive cap status mismatch at {key}")
        caps += int(caps_here)
        left, right = list(origins)
        expected_sets = {
            "exhaustive": sorted(exhaustive_union[left] & exhaustive_union[right]),
            "bfs": sorted(bfs_union[left] & bfs_union[right]),
            "marker": sorted(mark_ends[left] & mark_ends[right]),
        }
        if expected_sets != row["shared_candidate_concepts"]:
            raise AssertionError(f"candidate set mismatch at {key}")
        if row["target_candidate"] != {method: base["target"] in values for method, values in expected_sets.items()}:
            raise AssertionError(f"target candidate mismatch at {key}")
        if row["target_candidate"]["marker"] != base["predicted"]:
            raise AssertionError(f"archived marker prediction mismatch at {key}")
    if caps != 8:
        raise AssertionError(f"expected 8 capped graph records, found {caps}")
    if summarize(rows) != summary:
        raise AssertionError("summary does not recompute from raw method rows")
    print("PASS: checksums, source input hash, 1,620 records, all search outputs/work, candidate parity, 8 caps, and summary")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("outdir", nargs="?", default="results/faustus_representation_pilot/bfs_baseline_v2_20261203")
    args = parser.parse_args()
    verify((ROOT / args.outdir).resolve())


if __name__ == "__main__":
    main()
