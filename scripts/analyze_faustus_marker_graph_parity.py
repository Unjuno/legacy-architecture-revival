#!/usr/bin/env python3
"""Descriptive topology coverage for a saved R1 graph-parity archive."""
from __future__ import annotations
import argparse
import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    rows = [json.loads(line) for line in (args.archive / "graphs.jsonl").read_text().splitlines() if line.strip()]
    verified = [json.loads(line) for line in (args.archive / "per_graph_verification.jsonl").read_text().splitlines() if line.strip()]
    if len(rows) != 1200 or len(verified) != len(rows) or any(x["status"] != "PASS" for x in verified):
        raise SystemExit("ARCHIVE_PARITY_PREREQUISITE_FAILED")
    out = Counter(); labels = Counter(); degrees = []
    collisions = 0
    for g, v in zip(rows, verified):
        edges = g["edges"]
        outgoing = Counter(e[0] for e in edges)
        incoming = Counter(e[3] for e in edges)
        out["branching_graphs_outdegree_ge_2"] += any(n >= 2 for n in outgoing.values())
        out["converging_graphs_indegree_ge_2"] += any(n >= 2 for n in incoming.values())
        out["graphs_with_self_loop"] += any(e[0] == e[3] for e in edges)
        out["graphs_with_parallel_duplicate_edge"] += len({tuple(e) for e in edges}) < len(edges)
        out["graphs_with_registered_injected_cycle"] += int(int(g["graph_id"].rsplit("-", 1)[1]) % 7 == 0)
        labels.update(f"{e[1]}{'^-1' if e[2] else ''}" for e in edges)
        degrees.append(len(edges))
        collisions += v["expected_collisions"]
    report = {
        "status": "DESCRIPTIVE_TOPOLOGY_COVERAGE",
        "not_registered_hypothesis_test": True,
        "graphs": len(rows),
        "topology_counts": dict(sorted(out.items())),
        "edge_count_including_duplicates": {
            "minimum": min(degrees), "median": statistics.median(degrees), "maximum": max(degrees),
        },
        "directed_label_variant_counts": dict(sorted(labels.items())),
        "total_table3_candidates": collisions,
        "graphs_sha256": sha(args.archive / "graphs.jsonl"),
        "per_graph_verification_sha256": sha(args.archive / "per_graph_verification.jsonl"),
    }
    if args.output.exists():
        raise SystemExit("REFUSE_EXISTING_OUTPUT")
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
