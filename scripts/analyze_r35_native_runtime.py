#!/usr/bin/env python3
"""Registered seed-cluster analysis for R35 native runtime cells."""
from __future__ import annotations
import argparse, json, random
from pathlib import Path

SEED = 20261206
DRAWS = 20000

def percentile_draws(values: list[float], seed: int) -> tuple[float, float, list[float]]:
    rng = random.Random(seed)
    draws = [sum(values[rng.randrange(len(values))] for _ in values) / len(values) for _ in range(DRAWS)]
    ordered = sorted(draws)
    return ordered[499], ordered[19499], draws

def main() -> None:
    p = argparse.ArgumentParser(); p.add_argument("archive", type=Path); a = p.parse_args()
    cells = [json.loads(x) for x in (a.archive / "cells.jsonl").read_text().splitlines()]
    by_seed: dict[int, list[dict]] = {}
    for c in cells:
        if c["stratum"] == "balanced": by_seed.setdefault(c["seed"], []).append(c)
    speed_seed, rss_seed = [], []
    for seed, rows in sorted(by_seed.items()):
        if len(rows) != 8: raise ValueError(f"seed {seed}: expected 8 balanced cells, got {len(rows)}")
        speed_seed.append(sum(r["methods"]["sequential"]["complete_path_seconds"] /
                              r["methods"]["asynchronous"]["complete_path_seconds"] for r in rows) / 8)
        rss_seed.append(sum(r["methods"]["asynchronous"]["peak_rss_kib"] /
                            r["methods"]["sequential"]["peak_rss_kib"] for r in rows) / 8)
    if len(speed_seed) != 10: raise ValueError("expected ten primary seed clusters")
    speed_mean = sum(speed_seed)/10; rss_mean = sum(rss_seed)/10
    speed_low, speed_high, speed_draws = percentile_draws(speed_seed, SEED)
    rss_low, rss_high, rss_draws = percentile_draws(rss_seed, SEED+1)
    if speed_low >= 2 and rss_high <= 1: status = "PASS_NARROW_H3"
    elif speed_high < 2: status = "FAIL_NARROW_H3"
    else: status = "UNCERTAIN"
    output = {"status": status, "hypothesis": "backend-matched native owner-partitioned asynchronous vs indexed sequential H3",
      "analysis_unit": "equal mean of eight balanced size-depth-worker cell ratios within each of ten seed clusters",
      "speed_ratio_definition": "sequential/asynchronous complete_path_seconds", "speed_ratio_mean": speed_mean,
      "speed_ratio_seed_values": speed_seed, "speed_ratio_ci95_percentile": [speed_low, speed_high],
      "rss_ratio_definition": "asynchronous/sequential peak_rss_kib, where peak=max(sampled VmRSS,getrusage ru_maxrss)",
      "rss_ratio_mean": rss_mean, "rss_ratio_seed_values": rss_seed, "rss_ratio_ci95_percentile": [rss_low, rss_high],
      "bootstrap": {"cluster": "seed", "draws": DRAWS, "rng": "Python random.Random", "speed_seed": SEED,
                    "rss_seed": SEED+1, "percentile_order_indices_zero_based": [499,19499]},
      "speed_bootstrap_draws": speed_draws, "rss_bootstrap_draws": rss_draws,
      "decision": {"speed_lower_bound_required": 2.0, "rss_upper_bound_required": 1.0,
                   "pass": speed_low >= 2 and rss_high <= 1,
                   "fail": speed_high < 2},
      "scope": "R35 project-defined unary-Horn workload and native C++ implementation only; no H1/H2 or historical-cause claim"}
    (a.archive / "analysis.json").write_text(json.dumps(output, indent=2)+"\n")
    print(json.dumps({k:v for k,v in output.items() if "draws" not in k}, indent=2))
if __name__ == "__main__": main()
