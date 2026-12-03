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


def regex_elaboration_endpoints(raw_edges, origin):
    """Reachability for Table-2 I D* S C D*, independently over raw edge rows."""
    graph = defaultdict(list)
    for source, link, inverse, target in raw_edges:
        graph[source].append((link, inverse, target))
    transitions = {
        (0, "I", False): 1,
        (1, "D", False): 1,
        (1, "S", False): 2,
        (2, "C", False): 3,
        (3, "D", False): 3,
    }
    pending = [(origin, 0)]
    visited = set()
    accepted = set()
    while pending:
        node, state = pending.pop()
        if (node, state) in visited:
            continue
        visited.add((node, state))
        if state == 3:
            accepted.add(node)
        for link, inverse, target in graph[node]:
            next_state = transitions.get((state, link, inverse))
            if next_state is not None:
                pending.append((target, next_state))
    return accepted


def raw_target_candidate(row):
    left, right = row["origins"].values()
    left_ends = regex_elaboration_endpoints(row["graph_edges"], left)
    right_ends = regex_elaboration_endpoints(row["graph_edges"], right)
    return row["target"] in left_ends & right_ends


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
    candidate_checks = 0
    edge_metric_checks = 0
    for pair in pairs.values():
        oracle = pair["oracle"]
        degraded = pair["degraded"]
        for row in (oracle, degraded):
            regenerated = raw_target_candidate(row)
            if regenerated != row["predicted"]:
                raise AssertionError(f"regex-regenerated target candidate differs: {row['seed']}/{row['example_index']}/{row['system']}")
            recorded = any(
                candidate["suggestion_class"] == "Double Elaboration" and candidate["concept"] == row["target"]
                for candidate in row["candidate_suggestions"]
            )
            if recorded != regenerated:
                raise AssertionError("candidate suggestion rows disagree with independent regex result")
            candidate_checks += 1
        oracle_edges = {tuple(edge) for edge in oracle["graph_edges"]}
        degraded_edges = {tuple(edge) for edge in degraded["graph_edges"]}
        overlap = len(oracle_edges & degraded_edges)
        expected_precision = overlap / max(1, len(degraded_edges))
        expected_recall = overlap / len(oracle_edges)
        if degraded["edge_precision"] != expected_precision or degraded["edge_recall"] != expected_recall:
            raise AssertionError("edge precision/recall does not recompute from archived edge lists")
        if degraded["edge_count"] != len(degraded_edges):
            raise AssertionError("edge count does not match archived edges")
        edge_metric_checks += 1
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
    print(f"PASS: checksums, 1,620 rows, 810 pairs, 81 strata, {candidate_checks} regex candidate checks, {edge_metric_checks} edge-metric checks, oracle labels, and summary")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run_dir", nargs="?", default="results/faustus_representation_pilot/relation_task_v2_20261203")
    args = parser.parse_args()
    verify((ROOT / args.run_dir).resolve())


if __name__ == "__main__":
    main()
