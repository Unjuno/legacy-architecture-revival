#!/usr/bin/env python3
"""Verify archived synthetic marker-passing run counts and paired predictions."""
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.marker_passing_pilot.run_search_baseline_audit import exhaustive_dfs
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


def exact_layer_oracle(edges, source, target, pattern):
    frontier = {source}
    for label in pattern:
        frontier = {nxt for node in frontier for nxt, edge_label in edges[node] if edge_label == label}
        if not frontier:
            return False
    return target in frontier


def verify_search_queries(run_dir):
    """Regenerate graph/query pairs and validate gold labels independently."""
    rows = json.loads((run_dir / "metrics.json").read_text())
    query_rows = {}
    for row in rows:
        config = (row["seed"], row["nodes"], row["out_degree"], row["path_length"])
        query_rows.setdefault(config, {})[row["query_id"]] = row
    for (seed, nodes, degree, length), saved in query_rows.items():
        rng = random.Random(seed * 100000 + nodes * 100 + degree * 10 + length)
        pattern = tuple((i * 3 + 1) % 4 for i in range(length))
        edges = {node: [(rng.randrange(nodes), rng.randrange(4)) for _ in range(degree)] for node in range(nodes)}
        generated = []
        for positive in (True, False):
            for _ in range(10):
                if positive:
                    path = [rng.randrange(nodes) for _ in range(length + 1)]
                    for i, label in enumerate(pattern):
                        edges[path[i]].append((path[i + 1], label))
                    source, target = path[0], path[-1]
                else:
                    for _attempt in range(100000):
                        source, target = rng.randrange(nodes), rng.randrange(nodes)
                        if not exhaustive_dfs(edges, source, target, pattern)[0]:
                            break
                    else:
                        raise AssertionError("negative generation exhausted")
                generated.append((source, target, positive))
        rng.shuffle(generated)
        assert len(saved) == len(generated) == 20
        assert sum(gold for _, _, gold in generated) == 10
        for query_id, (source, target, gold) in enumerate(generated):
            row = saved[query_id]
            assert (row["source"], row["target"], row["gold"], tuple(row["pattern"])) == (source, target, gold, pattern), (run_dir.name, seed, nodes, degree, length, query_id)
            assert exact_layer_oracle(edges, source, target, pattern) == gold, (run_dir.name, seed, nodes, degree, length, query_id)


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
        if run in {"search_baseline_audit_20261203", "search_cost_audit_20261203"}:
            verify_search_queries(folder)
            print(f"PASS {run}: regenerated graph/query sets and independently rechecked gold labels")
        print(f"PASS {run}: {len(rows)} records, {expected_queries} query identities, all predictions correct, checksums valid")


if __name__ == "__main__":
    main()
