#!/usr/bin/env python3
"""Data-free check of per-property path-length balance under R107 density slots."""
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
    starts = {"fit": 307011, "dev": 307101, "confirm": 307201}
    properties = ("Elaboration", "Ref", "Filler", "View", "Constraint")
    by_density = {d: {p: [] for p in properties} for d in ("sparse", "dense")}
    by_split = defaultdict(list)
    paired = defaultdict(lambda: {
        d: {p: [] for p in properties} for d in ("sparse", "dense")
    })
    for split, first_seed in starts.items():
        for cluster in range(20):
            seed = first_seed + cluster
            for index in range(25):
                density = generator.density_for_id(split, seed, index)
                stream = SHA256CounterStream(split, seed, index, "witness_lengths")
                counts = defaultdict(int)
                for path in generator.ordered_path_instances():
                    n = len(generator.expand_path_tokens(path, stream))
                    counts[path.property_name] += n
                    by_density[density][path.property_name].append(n)
                    paired[(split, cluster)][density][path.property_name].append(n)
                by_split[(split, density)].append(dict(counts))

    summaries = {}
    paired_summaries = {}
    for density in ("sparse", "dense"):
        summaries[density] = {}
        for prop in properties:
            xs = by_density[density][prop]
            summaries[density][prop] = {
                "path_instance_n": len(xs), "mean_edges": statistics.mean(xs),
                "population_sd": statistics.pstdev(xs), "min": min(xs), "max": max(xs),
            }
    for prop in properties:
        diffs = []
        for cell in paired.values():
            diffs.append(
                statistics.mean(cell["sparse"][prop]) - statistics.mean(cell["dense"][prop])
            )
        paired_summaries[prop] = {
            "clusters": len(diffs), "mean_sparse_minus_dense": statistics.mean(diffs),
            "sample_sd": statistics.stdev(diffs), "min": min(diffs), "max": max(diffs),
        }
    split_summaries = {}
    for split in starts:
        split_summaries[split] = {}
        for density in ("sparse", "dense"):
            split_summaries[split][density] = {}
            records = by_split[(split, density)]
            for prop in properties:
                split_summaries[split][density][prop] = statistics.mean(
                    row.get(prop, 0) for row in records
                )
    return {
        "status": "PASS_MECHANICS_ONLY_DESCRIPTIVE_PROPERTY_COMPOSITION_AUDIT",
        "records_or_graphs_generated": 0, "labels_or_models_created": 0,
        "generate_record_called": False,
        "density_rule": "sparse iff (graph_index + cluster_ordinal) % 2 == 0",
        "per_property_path_length": summaries,
        "paired_cluster_differences": paired_summaries,
        "per_split_record_means": split_summaries,
        "interpretation": "descriptive over fixed candidate seeds; no inferential test or task outcome",
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
