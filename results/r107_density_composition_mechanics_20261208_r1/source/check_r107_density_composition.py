#!/usr/bin/env python3
"""Data-free audit of witness-path length balance under the proposed density rule."""
from __future__ import annotations

import json
import statistics
from collections import defaultdict
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_r107 import generator
from experiments.faustus_r107.contracts import SHA256CounterStream


def run() -> dict:
    starts = {"fit": 107011, "dev": 107101, "confirm": 107201}
    values = {"sparse": [], "dense": []}
    by_cluster = defaultdict(lambda: {"sparse": [], "dense": []})
    total_records = 0
    for split, first_seed in starts.items():
        for cluster_ordinal in range(20):
            seed = first_seed + cluster_ordinal
            for graph_index in range(25):
                density = generator.density_for_id(split, seed, graph_index)
                stream = SHA256CounterStream(split, seed, graph_index, "witness_lengths")
                witness_fact_count = sum(
                    len(generator.expand_path_tokens(path, stream))
                    for path in generator.ordered_path_instances()
                )
                values[density].append(witness_fact_count)
                by_cluster[(split, cluster_ordinal)][density].append(witness_fact_count)
                total_records += 1
    paired_differences = [
        statistics.mean(cell["sparse"]) - statistics.mean(cell["dense"])
        for cell in by_cluster.values()
    ]
    cells = {}
    for density in ("sparse", "dense"):
        cells[density] = {
            "n": len(values[density]),
            "mean_witness_facts": statistics.mean(values[density]),
            "population_sd": statistics.pstdev(values[density]),
            "min": min(values[density]),
            "max": max(values[density]),
        }
    per_split = {}
    for split in starts:
        per_split[split] = {
            density: {
                "n": sum(1 for (sp, _), v in by_cluster.items() if sp == split for _ in v[density]),
                "mean_witness_facts": statistics.mean(
                    x for (sp, _), v in by_cluster.items() if sp == split for x in v[density]
                ),
            }
            for density in ("sparse", "dense")
        }
    return {
        "status": "PASS_MECHANICS_ONLY_DESCRIPTIVE_COMPOSITION_AUDIT",
        "density_rule": "sparse iff (graph_index + cluster_ordinal) % 2 == 0",
        "records_or_graphs_generated": 0,
        "labels_or_models_created": 0,
        "generate_record_called": False,
        "records_counted": total_records,
        "witness_path_fact_distribution": cells,
        "per_split": per_split,
        "cluster_paired_mean_difference_sparse_minus_dense": {
            "clusters": len(paired_differences),
            "mean": statistics.mean(paired_differences),
            "sample_sd": statistics.stdev(paired_differences),
            "min": min(paired_differences),
            "max": max(paired_differences),
            "cluster_density_counts": sorted({
                (len(v["sparse"]), len(v["dense"])) for v in by_cluster.values()
            }),
        },
        "interpretation": "descriptive over fixed candidate seeds; no inferential claim or task outcome",
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
