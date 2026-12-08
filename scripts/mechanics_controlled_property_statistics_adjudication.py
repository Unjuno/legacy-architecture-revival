#!/usr/bin/env python3
"""Slow reference check for the replay-bound paired statistics builder."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import derive_controlled_property_statistics as production  # noqa: E402


def fixture() -> tuple[dict, dict]:
    left = {seed: {} for seed in production.SEEDS}
    right = {seed: {} for seed in production.SEEDS}
    # Unequal query totals and route errors by whole world prevent a query-level
    # or unpaired bootstrap from accidentally matching the frozen estimand.
    queries = [1, 3, 2]
    for si, seed in enumerate(production.SEEDS):
        for wi, q in enumerate(queries):
            wid = f"s{seed}_w{wi}"
            left[seed][wid] = (max(1, q - ((si + wi) % 2)), q)
            right[seed][wid] = (max(1, q - ((si + wi + 1) % 3)), q)
    return left, right


def reference(left: dict, right: dict, family: str, endpoint: str) -> tuple[list[float], str, np.ndarray]:
    cluster_count = len(left[production.SEEDS[0]])
    rng = np.random.Generator(np.random.PCG64(production.BOOTSTRAP_SEEDS[family]))
    draws = np.empty((production.REPLICATES, 1), dtype=np.float64)
    cursor = 0
    while cursor < production.REPLICATES:
        size = min(32, production.REPLICATES - cursor)
        seed_draw = rng.integers(0, 5, size=(size, 5))
        cluster_draw = rng.integers(0, cluster_count, size=(size, 5, cluster_count))
        for rep in range(size):
            values = []
            for occurrence in range(5):
                seed = production.SEEDS[int(seed_draw[rep, occurrence])]
                world_ids = sorted(left[seed])
                ln = ld = rn = rd = 0
                for index in cluster_draw[rep, occurrence]:
                    wid = world_ids[int(index)]
                    a, b = left[seed][wid]; c, d = right[seed][wid]
                    ln += a; ld += b; rn += c; rd += d
                values.append(rn / rd - ln / ld if endpoint == "accuracy_difference"
                              else (rn / rd) / (ln / ld))
            draws[cursor + rep, 0] = sum(values) / 5
        cursor += size
    return np.quantile(draws[:, 0], [0.025, 0.975]).tolist(), hashlib.sha256(draws.tobytes()).hexdigest(), draws


def run() -> dict:
    left, right = fixture()
    checks = {}
    for family, endpoint in (("H1", "accuracy_difference"), ("H2", "throughput_ratio"), ("H3", "accuracy_difference")):
        actual, actual_hash, actual_draws = production._bootstrap(left, right, family=family, endpoint=endpoint)
        expected, expected_hash, expected_draws = reference(left, right, family, endpoint)
        checks[f"{family}_{endpoint}"] = {"interval_equal_with_1e_14_tolerance": np.allclose(actual, expected, rtol=1e-14, atol=1e-14),
                                           "all_10000_draws_equal_with_1e_14_tolerance": np.allclose(actual_draws, expected_draws, rtol=1e-14, atol=1e-14),
                                           "reference_draw_sha256": expected_hash,
                                           "interval": actual, "draw_sha256": actual_hash}
    unpaired_rejected = False
    bad = {s: dict(v) for s, v in right.items()}
    del bad[production.SEEDS[0]][sorted(bad[production.SEEDS[0]])[0]]
    try:
        production._bootstrap(left, bad, family="H1", endpoint="accuracy_difference")
    except ValueError:
        unpaired_rejected = True
    status = "PASS_MECHANICS_ONLY" if all(x["interval_equal_with_1e_14_tolerance"] and x["all_10000_draws_equal_with_1e_14_tolerance"] for x in checks.values()) and unpaired_rejected else "FAIL_MECHANICS"
    return {"status": status, "scope": "synthetic only; no registered input or architecture result",
            "checks": checks, "unpaired_cluster_inventory_rejected": unpaired_rejected,
            "replicates": production.REPLICATES, "bootstrap_seeds": production.BOOTSTRAP_SEEDS}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
