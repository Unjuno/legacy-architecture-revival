#!/usr/bin/env python3
"""Data-free relation/inverse traversal balance audit for density ID slots."""
from __future__ import annotations
import json
from collections import defaultdict
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_r107 import generator
from experiments.faustus_r107.contracts import SHA256CounterStream


def run() -> dict:
    starts = {"fit": 107011, "dev": 107101, "confirm": 107201}
    counts = {density: defaultdict(int) for density in ("sparse", "dense")}
    per_graph = {density: defaultdict(list) for density in ("sparse", "dense")}
    total_graphs = 0
    for split, first_seed in starts.items():
        for cluster in range(20):
            seed = first_seed + cluster
            for index in range(25):
                density = generator.density_for_id(split, seed, index)
                stream = SHA256CounterStream(split, seed, index, "witness_lengths")
                local = defaultdict(int)
                for path in generator.ordered_path_instances():
                    for relation, inverse in generator.expand_path_tokens(path, stream):
                        key = f"{relation}_{'inverse' if inverse else 'forward'}"
                        counts[density][key] += 1
                        local[key] += 1
                for key, value in local.items():
                    per_graph[density][key].append(value)
                total_graphs += 1
    keys = sorted(set(counts["sparse"]) | set(counts["dense"]))
    summary = {}
    for key in keys:
        summary[key] = {
            density: {
                "total_traversals": counts[density][key],
                "mean_per_graph": statistics.mean(per_graph[density][key]),
            }
            for density in ("sparse", "dense")
        }
        summary[key]["sparse_minus_dense_total"] = counts["sparse"][key] - counts["dense"][key]
    return {
        "status": "PASS_MECHANICS_ONLY_DESCRIPTIVE_RELATION_DIRECTION_AUDIT",
        "records_or_graphs_generated": 0, "labels_or_models_created": 0,
        "generate_record_called": False, "candidate_slots": total_graphs,
        "density_rule": "sparse iff (graph_index + cluster_ordinal) % 2 == 0",
        "relation_direction_counts": summary,
        "total_traversals": {d: sum(counts[d].values()) for d in ("sparse", "dense")},
        "interpretation": "descriptive over fixed seed slots; no inferential or task claim",
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
