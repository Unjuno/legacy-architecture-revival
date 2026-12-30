#!/usr/bin/env python3
"""Compare production bootstrap primitive against scalar reference loops."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "experiments/controlled_property_inheritance/statistics.py"
SPEC = importlib.util.spec_from_file_location("controlled_property_statistics", MODULE_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load statistics primitive")
statistics = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(statistics)


def fixture() -> tuple[np.ndarray, np.ndarray]:
    # Five seeds, three whole-world clusters, two paired endpoints. Endpoint 0
    # is a query-weighted accuracy difference with unequal queries per world;
    # endpoint 1 is a positive speed ratio numerator/denominator.
    queries = np.array([1.0, 3.0, 2.0])
    num = np.empty((5, 3, 2), dtype=np.float64)
    den = np.empty_like(num)
    for seed_index in range(5):
        num[seed_index, :, 0] = np.array([-1.0, 3.0, 0.0])
        den[seed_index, :, 0] = queries
        num[seed_index, :, 1] = np.array([8.0, 12.0, 10.0]) + seed_index
        den[seed_index, :, 1] = np.array([4.0, 4.0, 5.0]) + 0.2 * seed_index
    return num, den


def reference_draws(num: np.ndarray, den: np.ndarray, replicates: int, seed: int, chunk_size: int) -> np.ndarray:
    rng = np.random.Generator(np.random.PCG64(seed))
    output = np.empty((replicates, num.shape[2]), dtype=np.float64)
    cursor = 0
    while cursor < replicates:
        size = min(chunk_size, replicates - cursor)
        seed_draws = rng.integers(0, 5, size=(size, 5))
        world_draws = rng.integers(0, num.shape[1], size=(size, 5, num.shape[1]))
        for local in range(size):
            seed_ratios = []
            for occurrence, seed_index in enumerate(seed_draws[local]):
                clusters = world_draws[local, occurrence]
                seed_ratios.append(num[seed_index, clusters].sum(axis=0) / den[seed_index, clusters].sum(axis=0))
            output[cursor + local] = np.mean(seed_ratios, axis=0)
        cursor += size
    return output


def run() -> dict:
    num, den = fixture()
    reps, seed, chunk = 10_000, 910007, 32
    actual = statistics.hierarchical_paired_bootstrap(num, den, replicates=reps, seed=seed, chunk_size=chunk)
    reference = reference_draws(num, den, reps, seed, chunk)
    agreement = np.allclose(actual["draws"], reference, rtol=1e-14, atol=1e-14)
    rejects_bad_denominator = _rejects_nonpositive_denominator(num, den)
    _, means = statistics.point_ratio(num, den)
    return {
        "status": "PASS_MECHANICS_ONLY" if agreement and rejects_bad_denominator else "FAIL_MECHANICS",
        "scope": "synthetic paired endpoint matrix; no registered rows or model results",
        "endpoints": ["query_weighted_B_minus_A", "paired_speed_ratio"],
        "equal_seed_point_means_by_endpoint": np.asarray(means).tolist(),
        "bootstrap_replicates": reps,
        "pcg64_seed": seed,
        "reference_matches_all_draws_with_1e-14_tolerance": bool(agreement),
        "maximum_absolute_draw_difference": float(np.max(np.abs(actual["draws"] - reference))),
        "intervals_95": actual["intervals_95"],
        "draw_sha256": actual["draw_sha256"],
        "nonpositive_denominator_rejected": rejects_bad_denominator,
    }


def _rejects_nonpositive_denominator(num: np.ndarray, den: np.ndarray) -> bool:
    broken = den.copy()
    broken[0, 0, 0] = 0
    try:
        statistics.hierarchical_paired_bootstrap(num, broken, replicates=1)
    except ValueError:
        return True
    return False


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
