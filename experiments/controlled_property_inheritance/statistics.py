"""Query-weighted paired hierarchical bootstrap primitives.

This module accepts already paired per-world/per-KB numerators and denominators.
It deliberately does not read predictions, world annotations, or timing logs; an
independent replay/adjudicator must validate those records before calling it.
"""
from __future__ import annotations

import hashlib

import numpy as np


def point_ratio(numerators: np.ndarray, denominators: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return per-seed ratio-of-sums and equal-seed mean for [seed, cluster, metric]."""
    numerators = np.asarray(numerators, dtype=np.float64)
    denominators = np.asarray(denominators, dtype=np.float64)
    _validate(numerators, denominators)
    per_seed = numerators.sum(axis=1) / denominators.sum(axis=1)
    return per_seed, per_seed.mean(axis=0)


def hierarchical_paired_bootstrap(
    numerators: np.ndarray,
    denominators: np.ndarray,
    *,
    replicates: int = 10_000,
    seed: int = 910007,
    chunk_size: int = 32,
) -> dict:
    """Resample seeds, then paired clusters; preserve whole-cluster query totals.

    Arrays have shape [5 seeds, equal number of independent clusters per seed,
    endpoints]. Each endpoint is a ratio of summed numerators/denominators
    within a seed occurrence. Endpoint columns share all sampled indices.
    """
    numerators = np.asarray(numerators, dtype=np.float64)
    denominators = np.asarray(denominators, dtype=np.float64)
    _validate(numerators, denominators)
    if replicates <= 0 or chunk_size <= 0:
        raise ValueError("replicates and chunk_size must be positive")
    seed_count, cluster_count, metric_count = numerators.shape
    if seed_count != 5 or cluster_count == 0 or metric_count == 0:
        raise ValueError("registered design requires five seeds and nonempty clusters/endpoints")

    rng = np.random.Generator(np.random.PCG64(seed))
    draws = np.empty((replicates, metric_count), dtype=np.float64)
    cursor = 0
    while cursor < replicates:
        size = min(chunk_size, replicates - cursor)
        sampled_seeds = rng.integers(0, seed_count, size=(size, seed_count))
        sampled_clusters = rng.integers(0, cluster_count, size=(size, seed_count, cluster_count))
        selected_num = numerators[sampled_seeds[:, :, None], sampled_clusters, :]
        selected_den = denominators[sampled_seeds[:, :, None], sampled_clusters, :]
        per_seed = selected_num.sum(axis=2) / selected_den.sum(axis=2)
        draws[cursor : cursor + size] = per_seed.mean(axis=1)
        cursor += size
    intervals = np.quantile(draws, [0.025, 0.975], axis=0)
    return {
        "replicates": replicates,
        "pcg64_seed": seed,
        "cluster_count_per_seed": cluster_count,
        "endpoint_count": metric_count,
        "intervals_95": intervals.T.tolist(),
        "draw_sha256": hashlib.sha256(draws.tobytes()).hexdigest(),
        "draws": draws,
    }


def _validate(numerators: np.ndarray, denominators: np.ndarray) -> None:
    if numerators.shape != denominators.shape or numerators.ndim != 3:
        raise ValueError("numerator and denominator arrays must share [seed, cluster, endpoint] shape")
    if not np.isfinite(numerators).all() or not np.isfinite(denominators).all():
        raise ValueError("bootstrap inputs must be finite")
    if (denominators <= 0).any():
        raise ValueError("all cluster denominators must be positive")
