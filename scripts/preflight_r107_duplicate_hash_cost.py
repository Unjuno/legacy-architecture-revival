#!/usr/bin/env python3
"""Shape-only profile of one R107 role-colored WL duplicate prefilter."""
from __future__ import annotations

import json
import platform
import resource
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r107 import auditor


def shape_record(fact_count: int, density: str) -> dict:
    # A coprime modular stride spreads shape-only facts over nodes/relations.
    # This is deterministic arithmetic, not the registered SHA-counter sampler.
    universe_size = 80 * 6 * 79
    indices = [(7919 * i + 11) % universe_size for i in range(fact_count)]
    facts = [list(auditor._fact_from_noise_index(index)) for index in indices]
    return {
        "schema": "r107-graph-v1",
        "node_count": 80,
        "primitive_facts": facts,
        "marker_origins": [[f"m{i:02d}", i] for i in range(12)],
        "candidate_targets": list(range(12, 28)),
        "density": density,
        "split": "fit",
        "cluster_root_seed": 900000,
        "graph_index": 0,
        "graph_uid": "fit/900000/0",
    }


def run(output: Path) -> dict:
    import networkx as nx

    rows = []
    for density, fact_count in (("sparse", 160), ("dense", 640)):
        record = shape_record(fact_count, density)
        assert record["node_count"] == 80 and len(record["primitive_facts"]) == fact_count
        auditor.canonical_input_bytes(record)
        source_count = len({row[0] for row in record["primitive_facts"]})
        relation_count = len({row[1] for row in record["primitive_facts"]})
        directed_pair_count = len({(row[0], row[2]) for row in record["primitive_facts"]})
        values = []
        for iteration in range(9):
            start = time.perf_counter_ns()
            key = auditor._role_wl_hash(record)
            elapsed = time.perf_counter_ns() - start
            if iteration >= 2:
                values.append(elapsed)
        rows.append({
            "density_shape": density,
            "primitive_facts": fact_count,
            "distinct_sources": source_count,
            "distinct_relations": relation_count,
            "distinct_directed_node_pairs": directed_pair_count,
            "fact_index_pattern": "(7919*i+11) mod 37920; deterministic shape only",
            "warmups": 2,
            "repeats": 7,
            "wl_hash_median_ms": statistics.median(values) / 1e6,
            "wl_hash_max_ms": max(values) / 1e6,
            "role_wl_key": key,
            "projected_1500_hash_seconds": statistics.median(values) * 1500 / 1e9,
        })
    report = {
        "status": "SHAPE_ONLY_WL_PREFILTER_PROFILE_NOT_SPLIT_AUDIT",
        "created_registered_graphs": 0,
        "created_labels": 0,
        "created_models": 0,
        "shape_records_are_task_data": False,
        "measurement": {
            "python": platform.python_version(),
            "networkx": nx.__version__,
            "timer": "perf_counter_ns",
            "rss_max_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
        "wl_prefilter_cells": rows,
        "split_size": 1500,
        "all_pair_count_if_unfiltered": 1500 * 1499 // 2,
        "estimated_exact_vf2_calls_if_all_wl_hashes_unique": 0,
        "worst_case_exact_vf2_calls_if_all_hashes_identical": 1500 * 1499 // 2,
        "limitations": [
            "The hand-shaped fact lists use a deterministic modular-stride topology; they do not represent generated graphs or realistic degree distributions.",
            "The 1500-hash projection multiplies two single-record shape timings; it is not a batch measurement or complete split-generation time.",
            "Exact VF2 comparison cost under realistic WL bucket occupancy is unmeasured; the all-pairs count is a combinatorial worst-case bound, not an expected call count.",
            "This excludes graph generation, noise sampling, path labeling, canonical JSON, disk I/O, and duplicate manifest output.",
        ],
    }
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.output), sort_keys=True, indent=2))
