#!/usr/bin/env python3
"""Verify archived synthetic marker-passing run counts and paired predictions."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results" / "marker_passing_pilot"
EXPECTED = {
    "run_20261203": (600, 300, {"marker_state_bfs", "layered_bfs"}),
    "structured_20261203": (240, 240, None),
    "scaling_20261203": (720, 720, None),
    "stratified_scaling_20261203": (1440, 1440, None),
    "traversal_compare_20261203": (1440, 720, {"path_enumeration_dfs", "marker_state_merge"}),
    "search_baselines_20261203": (2160, 720, {"exhaustive_dfs", "fifo_layered_bfs", "lifo_marker_states"}),
    "order_sensitivity_20261203": (14400, 720, {"fifo", "lifo"}),
    "search_baseline_audit_20261203": (3600, 720, {"exhaustive_dfs", "deque_fifo_states", "lifo_merged_states", "layer_set_scan", "layer_set_label_index"}),
    "search_cost_audit_20261203": (3600, 720, {"exhaustive_dfs", "deque_fifo_states", "lifo_merged_states", "layer_set_scan", "layer_set_label_index"}),
}


def verify_checksum(run_dir):
    sums = run_dir / "SHA256SUMS"
    for line in sums.read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        path = run_dir / name.strip()
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        assert actual == digest, f"checksum mismatch: {path}"


def query_key(row, run):
    key = [row["seed"], row["query_id"]]
    for field in ("nodes", "out_degree", "path_length"):
        if field in row:
            key.append(row[field])
    if run == "order_sensitivity_20261203":
        key.append(row["neighbor_order"])
    return tuple(key)


def main():
    for run, (expected_rows, expected_queries, methods) in EXPECTED.items():
        folder = BASE / run
        verify_checksum(folder)
        rows = json.loads((folder / "metrics.json").read_text())
        summary = json.loads((folder / "summary.json").read_text())
        assert len(rows) == expected_rows, (run, len(rows), expected_rows)
        keys = {query_key(row, run) for row in rows}
        # Order sensitivity's raw records repeat each query for 10 neighbor orders;
        # query count here is the number of base query identities, before orders.
        if run == "order_sensitivity_20261203":
            keys = {key[:-1] for key in keys}
        assert len(keys) == expected_queries, (run, len(keys), expected_queries)
        assert all(row["correct"] and row["predicted"] == row["gold"] for row in rows), run
        if methods:
            assert {row["method"] for row in rows} == methods, run
            by_query = {}
            for row in rows:
                k = query_key(row, run)
                by_query.setdefault(k, set()).add(row["method"])
            assert all(v == methods for v in by_query.values()), run
        assert len(summary) > 0
        print(f"PASS {run}: {len(rows)} records, {expected_queries} query identities, all predictions correct, checksums valid")


if __name__ == "__main__":
    main()
