#!/usr/bin/env python3
"""Data-free mechanics for query-weighted hierarchical paired bootstrap."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np


SEEDS = (11, 22, 33, 44, 55)
REPLICATES = 10_000
BOOTSTRAP_SEED = 910007


def fixture() -> dict[int, list[dict]]:
    # Each seed has a one-query and a three-query world. B wins one world and
    # loses the other, making the equal-world and per-question estimands differ.
    return {
        seed: [
            {"query_count": 1, "A": np.array([1], dtype=np.int8), "B": np.array([0], dtype=np.int8)},
            {"query_count": 3, "A": np.array([0, 0, 0], dtype=np.int8), "B": np.array([1, 1, 1], dtype=np.int8)},
        ]
        for seed in SEEDS
    }


def query_weighted_point(data: dict[int, list[dict]], route: str) -> tuple[list[float], float]:
    per_seed = []
    for seed in SEEDS:
        rows = data[seed]
        per_seed.append(sum(int(world[route].sum()) for world in rows) / sum(world["query_count"] for world in rows))
    return per_seed, sum(per_seed) / len(per_seed)


def slow_reference(data: dict[int, list[dict]], seed_draws: np.ndarray, world_draws: np.ndarray) -> np.ndarray:
    draws = np.empty(len(seed_draws), dtype=np.float64)
    for replicate, sampled_seed_indices in enumerate(seed_draws):
        seed_diffs = []
        for seed_index in sampled_seed_indices:
            seed = SEEDS[int(seed_index)]
            selected_worlds = [data[seed][int(index)] for index in world_draws[replicate, len(seed_diffs)]]
            a_correct = sum(int(world["A"].sum()) for world in selected_worlds)
            b_correct = sum(int(world["B"].sum()) for world in selected_worlds)
            total_queries = sum(world["query_count"] for world in selected_worlds)
            seed_diffs.append((b_correct - a_correct) / total_queries)
        draws[replicate] = sum(seed_diffs) / len(seed_diffs)
    return draws


def vectorized(data: dict[int, list[dict]], seed_draws: np.ndarray, world_draws: np.ndarray) -> np.ndarray:
    # Preaggregate each cluster. Draw world clusters, then ratio-of-sums within
    # sampled seed occurrences; query rows are never sampled independently.
    sums = np.array(
        [[world["B"].sum() - world["A"].sum() for world in data[seed]] for seed in SEEDS], dtype=np.float64
    )
    counts = np.array([[world["query_count"] for world in data[seed]] for seed in SEEDS], dtype=np.float64)
    sampled_sums = sums[seed_draws[:, :, None], world_draws]
    sampled_counts = counts[seed_draws[:, :, None], world_draws]
    per_seed_occurrence = sampled_sums.sum(axis=2) / sampled_counts.sum(axis=2)
    return per_seed_occurrence.mean(axis=1)


def run() -> dict:
    data = fixture()
    a_per_seed, a_mean = query_weighted_point(data, "A")
    b_per_seed, b_mean = query_weighted_point(data, "B")
    paired_seed_diffs = [b - a for a, b in zip(a_per_seed, b_per_seed, strict=True)]
    point_difference = sum(paired_seed_diffs) / len(paired_seed_diffs)
    equal_world_b = np.mean([world["B"].mean() for seed in SEEDS for world in data[seed]])

    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    seed_draws = rng.integers(0, len(SEEDS), size=(REPLICATES, len(SEEDS)))
    world_draws = rng.integers(0, 2, size=(REPLICATES, len(SEEDS), 2))
    reference = slow_reference(data, seed_draws, world_draws)
    optimized = vectorized(data, seed_draws, world_draws)
    q = np.quantile(optimized, [0.025, 0.975])
    return {
        "status": "PASS_MECHANICS_ONLY" if np.array_equal(reference, optimized) else "FAIL_MECHANICS",
        "scope": "synthetic five-seed paired fixture; unequal query counts per world; no registered data or model output",
        "point_estimates": {
            "A_per_seed": a_per_seed,
            "B_per_seed": b_per_seed,
            "A_equal_seed_mean": a_mean,
            "B_equal_seed_mean": b_mean,
            "paired_B_minus_A_equal_seed_mean": point_difference,
            "B_equal_world_mean_diagnostic_only": float(equal_world_b),
        },
        "bootstrap": {
            "replicates": REPLICATES,
            "pcg64_seed": BOOTSTRAP_SEED,
            "cluster_unit": "world",
            "resampling_order": "sample seeds with replacement, then worlds within each sampled seed occurrence",
            "query_rows_resampled_independently": False,
            "reference_matches_vectorized_all_draws": bool(np.array_equal(reference, optimized)),
            "paired_difference_percentile_95_ci": [float(q[0]), float(q[1])],
            "draw_sha256": hashlib.sha256(optimized.tobytes()).hexdigest(),
        },
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
