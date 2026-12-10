#!/usr/bin/env python3
"""Data-free mechanics for full-path throughput and paired speed estimands."""
from __future__ import annotations

import hashlib
import json

import numpy as np


SEEDS = (11, 22, 33, 44, 55)
REPLICATES = 10_000
RNG_SEED = 910009


def fixture(q: int) -> dict[int, list[dict]]:
    rows = {}
    for seed_index, seed in enumerate(SEEDS):
        rows[seed] = []
        for world_index in range(3):
            direct = 10.0 + seed_index + world_index
            extraction = 20.0 + seed_index
            compile_ns = 2.0 + world_index
            serving_c = q * (1.0 + 0.1 * seed_index)
            marker_setup = 3.0 + world_index
            marker_query = q * (0.5 + 0.02 * seed_index)
            mlp_setup = 4.0 + world_index
            mlp_query = q * (1.5 + 0.03 * seed_index)
            rows[seed].append(
                {
                    "world_id": f"s{seed}_w{world_index}",
                    "h2_q": q,
                    "h2_d_wall_ns": direct,
                    "h2_d_output_valid": not (seed_index == 0 and world_index == 0),
                    "h2_c_extract_compile_wall_ns": extraction + compile_ns,
                    "h2_c_serve_wall_ns": serving_c,
                    "h3_q": q,
                    "h3_marker_setup_wall_ns": marker_setup,
                    "h3_marker_query_wall_ns": marker_query,
                    "h3_mlp_setup_wall_ns": mlp_setup,
                    "h3_mlp_query_wall_ns": mlp_query,
                }
            )
    return rows


def h2_ratio(selected: list[dict]) -> float:
    q = sum(row["h2_q"] for row in selected)
    d_time = sum(row["h2_d_wall_ns"] for row in selected)
    c_time = sum(row["h2_c_extract_compile_wall_ns"] + row["h2_c_serve_wall_ns"] for row in selected)
    return (q / c_time) / (q / d_time)


def h3_ratio(selected: list[dict]) -> float:
    q = sum(row["h3_q"] for row in selected)
    marker_time = sum(row["h3_marker_setup_wall_ns"] + row["h3_marker_query_wall_ns"] for row in selected)
    mlp_time = sum(row["h3_mlp_setup_wall_ns"] + row["h3_mlp_query_wall_ns"] for row in selected)
    return (q / marker_time) / (q / mlp_time)


def slow_reference(data: dict[int, list[dict]], seed_draws: np.ndarray, world_draws: np.ndarray, ratio_fn) -> np.ndarray:
    output = np.empty(len(seed_draws), dtype=np.float64)
    for b, sampled_seed_indices in enumerate(seed_draws):
        per_seed = []
        for occurrence, seed_index in enumerate(sampled_seed_indices):
            rows = [data[SEEDS[int(seed_index)]][int(i)] for i in world_draws[b, occurrence]]
            per_seed.append(ratio_fn(rows))
        output[b] = sum(per_seed) / len(per_seed)
    return output


def vectorized_ratio_draws(data: dict[int, list[dict]], seed_draws: np.ndarray, world_draws: np.ndarray, h2: bool) -> np.ndarray:
    if h2:
        left = np.array([[r["h2_d_wall_ns"] for r in data[s]] for s in SEEDS])
        right = np.array([[r["h2_c_extract_compile_wall_ns"] + r["h2_c_serve_wall_ns"] for r in data[s]] for s in SEEDS])
    else:
        left = np.array([[r["h3_mlp_setup_wall_ns"] + r["h3_mlp_query_wall_ns"] for r in data[s]] for s in SEEDS])
        right = np.array([[r["h3_marker_setup_wall_ns"] + r["h3_marker_query_wall_ns"] for r in data[s]] for s in SEEDS])
    sampled_left = left[seed_draws[:, :, None], world_draws].sum(axis=2)
    sampled_right = right[seed_draws[:, :, None], world_draws].sum(axis=2)
    # Query counts cancel because both paired routes answer the same Q rows.
    return (sampled_left / sampled_right).mean(axis=1)


def run() -> dict:
    cells = {}
    all_draw_hashes = []
    invalid_time_retained = False
    passed = True
    for label, q in [(f"H2_Q{q}", q) for q in (1, 4, 16)] + [(f"H3_n{n}_Q{q}", q) for n, qs in ((16, (1, 4, 16)), (64, (1, 16, 64))) for q in qs]:
        data = fixture(q)
        h2_point = np.mean([h2_ratio(data[seed]) for seed in SEEDS])
        h3_point = np.mean([h3_ratio(data[seed]) for seed in SEEDS])
        h2_without_setup = np.mean([
            (sum(r["h2_q"] for r in data[s]) / sum(r["h2_c_serve_wall_ns"] for r in data[s])) /
            (sum(r["h2_q"] for r in data[s]) / sum(r["h2_d_wall_ns"] for r in data[s]))
            for s in SEEDS
        ])
        for seed in SEEDS:
            rows = data[seed]
            all_wall_ns = sum(r["h2_d_wall_ns"] for r in rows)
            valid_only_wall_ns = sum(r["h2_d_wall_ns"] for r in rows if r["h2_d_output_valid"])
            if any(not r["h2_d_output_valid"] for r in rows):
                invalid_time_retained |= all_wall_ns > valid_only_wall_ns
        rng = np.random.Generator(np.random.PCG64(RNG_SEED))
        seed_draws = rng.integers(0, len(SEEDS), size=(REPLICATES, len(SEEDS)))
        world_draws = rng.integers(0, 3, size=(REPLICATES, len(SEEDS), 3))
        h2_ref = slow_reference(data, seed_draws, world_draws, h2_ratio)
        h2_vec = vectorized_ratio_draws(data, seed_draws, world_draws, h2=True)
        h3_ref = slow_reference(data, seed_draws, world_draws, h3_ratio)
        h3_vec = vectorized_ratio_draws(data, seed_draws, world_draws, h2=False)
        matched = np.allclose(h2_ref, h2_vec, rtol=1e-14, atol=1e-14) and np.allclose(h3_ref, h3_vec, rtol=1e-14, atol=1e-14)
        passed &= matched and h2_point < h2_without_setup
        common = {
            "query_count": q,
            "slow_reference_matches_vectorized_all_draws_with_1e-14_tolerance": bool(matched),
            "maximum_absolute_draw_difference": float(max(np.max(np.abs(h2_ref-h2_vec)), np.max(np.abs(h3_ref-h3_vec)))),
        }
        if label.startswith("H2_"):
            cells[label] = {
                **common,
                "H2_C_over_D_point": float(h2_point),
                "H2_C_over_D_95_ci": np.quantile(h2_vec, [0.025, 0.975]).tolist(),
                "H2_C_over_D_if_setup_omitted_diagnostic": float(h2_without_setup),
            }
        else:
            cells[label] = {
                **common,
                "H3_marker_over_MLP_point": float(h3_point),
                "H3_marker_over_MLP_95_ci": np.quantile(h3_vec, [0.025, 0.975]).tolist(),
            }
        all_draw_hashes.append(h2_vec.tobytes() + h3_vec.tobytes())
    passed &= invalid_time_retained
    return {
        "status": "PASS_MECHANICS_ONLY" if passed else "FAIL_MECHANICS",
        "scope": "synthetic paired wall-time records; no actual timing or registered data",
        "estimator": "within each seed, sum expected answers / sum full-path wall time; paired ratio of route throughputs; equal mean across seeds",
        "h2_C_time_includes_extraction_compile_each_Q_cell": True,
        "h3_time_includes_setup_and_query_serving": True,
        "invalid_output_time_retained_in_route_denominator": invalid_time_retained,
        "cells": cells,
        "bootstrap": {
            "replicates": REPLICATES,
            "pcg64_seed": RNG_SEED,
            "paired_world_cluster_draws_reused": True,
            "speed_ratio_percentile_95_intervals": "reported per registered synthetic Q/scale cell above",
            "slow_reference_matches_vectorized_all_draws": all(item["slow_reference_matches_vectorized_all_draws_with_1e-14_tolerance"] for item in cells.values()),
            "draw_sha256": hashlib.sha256(b"".join(all_draw_hashes)).hexdigest(),
        },
        "limitation": "formula mechanics only; timing record capture and production adjudication remain unimplemented",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
