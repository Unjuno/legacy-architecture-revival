#!/usr/bin/env python3
"""Exhaustive tiny-graph parity audit for the two R107 path implementations.

Enumerates every simple directed relation-fact set of size 0..3 on four nodes.
No random numbers, R107 split IDs, generator calls, labels from generated rows,
or model outputs are used.
"""
from __future__ import annotations

from itertools import combinations
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r107 import auditor, contracts  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    families = (
        {"name": "four_nodes_up_to_three_facts", "node_count": 4, "max_facts": 3,
         "origins": {"m00": 0, "m01": 1}, "targets": (2, 3)},
        {"name": "three_nodes_up_to_four_facts", "node_count": 3, "max_facts": 4,
         "origins": {"m00": 0, "m01": 1}, "targets": (2,)},
    )
    family_reports = []
    total_checked = 0
    total_candidate_vectors = 0
    mismatch = None

    for family in families:
        nodes = range(family["node_count"])
        universe = [
            (source, label, target)
            for source in nodes
            for label in contracts.LABEL_ORDER
            for target in nodes
            if source != target
        ]
        possible_by_edge_count = {
            str(k): math.comb(len(universe), k) for k in range(family["max_facts"] + 1)
        }
        checked_by_edge_count = {}
        family_checked = 0
        family_mismatch = None
        for edge_count in range(family["max_facts"] + 1):
            layer_count = 0
            for facts in combinations(universe, edge_count):
                graph = contracts.primitive_facts_to_traversal_graph(facts, family["node_count"])
                record = {
                    "primitive_facts": facts,
                    "marker_origins": tuple(family["origins"].items()),
                    "candidate_targets": family["targets"],
                }
                actual_halves = auditor.enumerate_halves(record)
                oracle_halves = contracts.regex_position_oracle(graph, family["origins"])
                if actual_halves != oracle_halves:
                    family_mismatch = {
                        "family": family["name"], "kind": "accepted_halves",
                        "facts": [list(row) for row in facts],
                        "symmetric_difference": [
                            list(row) for row in sorted(actual_halves ^ oracle_halves)
                        ],
                    }
                    break
                for target in family["targets"]:
                    query = ("m00", "m01", target)
                    actual_bits = auditor.candidate_vector(record, query, actual_halves)
                    oracle_bits = contracts.table3_bits_for_query(oracle_halves, query)
                    total_candidate_vectors += 1
                    if actual_bits != oracle_bits:
                        family_mismatch = {
                            "family": family["name"], "kind": "table3_candidate_vector",
                            "facts": [list(row) for row in facts], "target": target,
                            "auditor_bits": list(actual_bits), "oracle_bits": list(oracle_bits),
                        }
                        break
                if family_mismatch:
                    break
                layer_count += 1
                family_checked += 1
            checked_by_edge_count[str(edge_count)] = layer_count
            if family_mismatch:
                break
        family_total = sum(possible_by_edge_count.values())
        family_reports.append({
            "name": family["name"],
            "node_count": family["node_count"],
            "max_facts": family["max_facts"],
            "primitive_fact_universe_size": len(universe),
            "possible_graphs_by_fact_count": possible_by_edge_count,
            "checked_graphs_by_fact_count": checked_by_edge_count,
            "possible_graphs_total": family_total,
            "checked_graphs_total": family_checked,
            "candidate_targets_per_graph": len(family["targets"]),
        })
        total_checked += family_checked
        if family_mismatch:
            mismatch = family_mismatch
            break

    status = "PASS_EXHAUSTIVE_TINY_GRAPH_PARITY" if mismatch is None else "FAIL_PARITY"
    result = {
        "status": status,
        "relation_labels": list(contracts.LABEL_ORDER),
        "families": family_reports,
        "possible_graphs_total": sum(f["possible_graphs_total"] for f in family_reports),
        "checked_graphs_total": total_checked,
        "candidate_vectors_compared": total_candidate_vectors,
        "accepted_halves_mismatches": 0 if mismatch is None else int(mismatch["kind"] == "accepted_halves"),
        "candidate_vector_mismatches": 0 if mismatch is None else int(mismatch["kind"] == "table3_candidate_vector"),
        "mismatch_example": mismatch,
        "randomness_used": False,
        "registered_or_prototype_ids_used": False,
        "generator_called": False,
        "shared_specification_limit": "Both implementations encode the same Norvig Table-2/Table-3 transcription; parity is algorithmic only and is not semantic validation.",
        "git_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "sha256": {
            "auditor.py": sha256(ROOT / "experiments/faustus_r107/auditor.py"),
            "contracts.py": sha256(ROOT / "experiments/faustus_r107/contracts.py"),
            "check_r107_small_graph_oracle_parity.py": sha256(Path(__file__).resolve()),
        },
    }
    output = ROOT / "results/r107_small_graph_oracle_parity_20261208_r1/parity.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    if mismatch:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
