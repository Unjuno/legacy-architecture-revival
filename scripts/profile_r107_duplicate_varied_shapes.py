#!/usr/bin/env python3
"""Temporary varied-topology R107 duplicate audit cost profile (no task labels)."""
from __future__ import annotations

import hashlib
import json
import resource
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_r107 import auditor


def fixture_graph(density: str, seed: int, identity: str, split: str, split_seed: int, index: int) -> dict:
    """Deterministic varied noise facts over a plausible R107-shaped shell."""
    count = {"sparse": 160, "dense": 640}[density]
    rng = auditor._ReferenceCounterStream(split, seed, index, f"temporary_profile_{identity}")
    facts: set[tuple[int, str, int]] = set()
    while len(facts) < count:
        facts.add(auditor._fact_from_noise_index(rng.randbelow(80 * 6 * 79)))
    permutation_rng = auditor._ReferenceCounterStream(split, seed, index, f"temporary_permutation_{identity}")
    permutation = auditor._reference_permutation(permutation_rng)
    inverse = [0] * 80
    for new, old in enumerate(permutation):
        inverse[old] = new
    return {
        "schema": "r107-graph-v1", "node_count": 80,
        "primitive_facts": [[inverse[s], relation, inverse[t]] for s, relation, t in sorted(facts)],
        "marker_origins": [[f"m{i:02d}", inverse[i]] for i in range(12)],
        "candidate_targets": [inverse[i] for i in range(12, 28)],
        "density": density, "split": split, "cluster_root_seed": split_seed,
        "graph_index": index, "graph_uid": f"{split}/{split_seed}/{index}",
    }


def valid_id_slots(density: str) -> list[tuple[str, int, int]]:
    # Deliberately outside the preregistered namespace and outside the
    # superseded 107xxx prototype namespace. These are temporary-only IDs.
    slots = []
    for cluster_ordinal in range(60):
        seed = 900000 + cluster_ordinal
        for graph_index in range(25):
            slot_density = "sparse" if (graph_index + cluster_ordinal) % 2 == 0 else "dense"
            if slot_density == density:
                slots.append(("fit", seed, graph_index))
    return slots


def make_collection(n: int, density: str, duplicate_fraction: float, seed_offset: int = 0) -> list[dict]:
    slots = valid_id_slots(density)
    if n > len(slots):
        raise ValueError("requested records exceed valid unique ID slots for this density")
    unique_n = max(1, round(n * (1.0 - duplicate_fraction)))
    unique = []
    for i in range(unique_n):
        split, seed, index = slots[i]
        unique.append(fixture_graph(density, seed + seed_offset, f"g{i}", split, seed, index))
    rows = []
    for i in range(n):
        src = unique[i % unique_n]
        split, root, graph_index = slots[i]
        clone = dict(src)
        clone["split"], clone["cluster_root_seed"], clone["graph_index"] = split, root, graph_index
        clone["graph_uid"] = f"{split}/{root}/{graph_index}"
        rows.append(clone)
    return rows


def profile_cell(n: int, density: str, duplicate_fraction: float, repeats: int) -> dict:
    rows = make_collection(n, density, duplicate_fraction, seed_offset=n * 13 + (0 if density == "sparse" else 7))
    hash_times, scan_times = [], []
    bucket_stats = None
    dup_count = None
    for _ in range(repeats):
        start = time.perf_counter()
        hashes = [auditor._role_wl_hash(row) for row in rows]
        hash_times.append(time.perf_counter() - start)
        buckets: dict[str, list[int]] = {}
        for i, key in enumerate(hashes): buckets.setdefault(key, []).append(i)
        bucket_stats = sorted((len(indices) for indices in buckets.values()), reverse=True)
        start = time.perf_counter()
        pairs = auditor.duplicate_pairs(rows)
        scan_times.append(time.perf_counter() - start)
        dup_count = len(pairs)
    return {
        "record_count": n, "density_shape": density, "requested_duplicate_fraction": duplicate_fraction,
        "unique_templates": max(1, round(n * (1.0 - duplicate_fraction))),
        "wl_bucket_count": len(bucket_stats), "largest_wl_buckets": bucket_stats[:10],
        "wl_hash_seconds_median": statistics.median(hash_times),
        "full_scan_seconds_median": statistics.median(scan_times),
        "full_scan_seconds_min": min(scan_times), "full_scan_seconds_max": max(scan_times),
        "duplicate_pairs_found": dup_count,
        "all_pair_count": n * (n - 1) // 2,
    }


def run(output: Path, max_n: int, repeats: int) -> dict:
    cells = []
    for n in sorted({24, min(250, max_n), max_n}):
        for density in ("sparse", "dense"):
            for duplicate_fraction in (0.0, 0.10):
                cells.append(profile_cell(n, density, duplicate_fraction, repeats))
    report = {
        "status": "TEMPORARY_VARIED_TOPOLOGY_RESOURCE_PROFILE_NOT_REGISTERED_DATA",
        "records_are_noise_only_shape_fixtures": True,
        "registered_records_created": 0, "labels_created": 0, "models_created": 0,
        "max_n": max_n, "repeats": repeats,
        "python": sys.version.split()[0], "networkx": __import__("networkx").__version__,
        "process_hwm_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "cells": cells,
        "limitations": [
            "Noise-only graph topology omits the ten planted witness paths and is not task-semantic data.",
            "Requested duplicate fractions are created by exact copies; unrelated graphs are deterministic fixtures, not independent random samples.",
            "24/250/750 scale covers only pair screening; 750 per density corresponds to 250 records per split across three splits, not 750 per split.",
            "The profile excludes witness construction, generation overhead, label extraction, serialization, model fit, and inference.",
            "Wall timings are one host/backend and are not architecture-efficiency evidence.",
        ],
    }
    if output.exists(): raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--max-n", type=int, default=500)
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(run(args.output, args.max_n, args.repeats), sort_keys=True, indent=2))
