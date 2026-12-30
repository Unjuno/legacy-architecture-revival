#!/usr/bin/env python3
"""Seed-cluster analysis for the preregistered R34 runtime comparison."""
from __future__ import annotations

import argparse
import json
import random
import statistics
from pathlib import Path

SEEDS = (101, 211, 307, 401, 503, 601, 701, 809, 907, 1009)
DRAWS = 20000
BOOTSTRAP_SEED = 20261205


def bootstrap(values: list[float]) -> tuple[list[float], list[float]]:
    rng = random.Random(BOOTSTRAP_SEED)
    draws = sorted(statistics.mean(rng.choices(values, k=len(values))) for _ in range(DRAWS))
    return [draws[499], draws[19499]], draws


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("archive", type=Path)
    args = ap.parse_args()
    root = args.archive
    audit = json.loads((root / "verification.json").read_text())
    if audit.get("status") != "R34_INDEPENDENT_AUDIT_PASS":
        result = {"status": "FAIL_NARROW_H3", "independent_audit": audit.get("status"),
                  "reason": "Registered D criterion treats any output/correctness audit failure as a narrow H3 failure.",
                  "claim_scope": "R34 project operationalization only; no broad SHRUTI conclusion"}
        (root / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
        return
    cells = [json.loads(line) for line in (root / "cells.jsonl").read_text().splitlines()]
    primary = [x for x in cells if x["stratum"] == "balanced"]
    speed_by_seed = {seed: [] for seed in SEEDS}
    memory_by_seed = {seed: [] for seed in SEEDS}
    cell_records = []
    for cell in primary:
        seq = cell["methods"]["sequential"]
        par = cell["methods"]["asynchronous"]
        speed = seq["complete_path_seconds"] / par["complete_path_seconds"]
        mem = par["sampled_peak_process_tree_rss_kib"] / seq["sampled_peak_process_tree_rss_kib"]
        speed_by_seed[cell["seed"]].append(speed)
        memory_by_seed[cell["seed"]].append(mem)
        cell_records.append({"cell_id": cell["cell_id"], "speedup_sequential_over_async": speed,
                             "peak_rss_async_over_sequential": mem,
                             "sequential_seconds": seq["complete_path_seconds"],
                             "asynchronous_seconds": par["complete_path_seconds"],
                             "sequential_peak_rss_kib": seq["sampled_peak_process_tree_rss_kib"],
                             "asynchronous_peak_rss_kib": par["sampled_peak_process_tree_rss_kib"]})
    seed_speed = [statistics.mean(speed_by_seed[s]) for s in SEEDS]
    seed_memory = [statistics.mean(memory_by_seed[s]) for s in SEEDS]
    speed_ci, speed_draws = bootstrap(seed_speed)
    memory_ci, memory_draws = bootstrap(seed_memory)
    if speed_ci[0] >= 2.0 and memory_ci[1] <= 1.0:
        decision = "PASS_NARROW_H3"
    elif speed_ci[1] < 2.0:
        decision = "FAIL_NARROW_H3"
    else:
        decision = "UNCERTAIN"
    hubs = []
    for cell in cells:
        if cell["stratum"] == "hub":
            seq = cell["methods"]["sequential"]
            par = cell["methods"]["asynchronous"]
            hubs.append({"cell_id": cell["cell_id"],
                         "speedup_sequential_over_async": seq["complete_path_seconds"] / par["complete_path_seconds"],
                         "peak_rss_async_over_sequential": par["sampled_peak_process_tree_rss_kib"] / seq["sampled_peak_process_tree_rss_kib"]})
    result = {
        "status": decision,
        "independent_audit": audit["status"],
        "claim_scope": "balanced synthetic unary-Horn workload; single host; R34 operationalization; H3 only",
        "primary": {
            "balanced_cells": len(primary), "seed_clusters": len(SEEDS), "cells_per_seed": 8,
            "bootstrap_draws": DRAWS, "bootstrap_seed": BOOTSTRAP_SEED,
            "seed_mean_speedups": dict(zip(map(str, SEEDS), seed_speed)),
            "speedup_mean": statistics.mean(seed_speed), "speedup_95_ci": speed_ci,
            "speedup_bootstrap_draws": speed_draws,
            "seed_mean_peak_rss_ratios": dict(zip(map(str, SEEDS), seed_memory)),
            "peak_rss_ratio_mean": statistics.mean(seed_memory), "peak_rss_ratio_95_ci": memory_ci,
            "peak_rss_ratio_bootstrap_draws": memory_draws,
            "registered_speed_gate": "lower 95% CI >= 2.0",
            "registered_memory_gate": "upper 95% CI <= 1.0",
        },
        "diagnostic_hub_stratum": {"cells": len(hubs), "cell_results": hubs},
        "balanced_cell_results": cell_records,
        "limitations": ["single shared CPU host", "project-defined asynchronous operationalization, not CM-5 replication",
                        "sampled process-tree RSS may miss sub-5ms peaks", "no learned representation or H1/H2 test"],
    }
    (root / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "status": result["status"],
        "seed_clusters": result["primary"]["seed_clusters"],
        "balanced_cells": result["primary"]["balanced_cells"],
        "speedup_mean": result["primary"]["speedup_mean"],
        "speedup_95_ci": result["primary"]["speedup_95_ci"],
        "peak_rss_ratio_mean": result["primary"]["peak_rss_ratio_mean"],
        "peak_rss_ratio_95_ci": result["primary"]["peak_rss_ratio_95_ci"],
        "limitations": result["limitations"],
    }, indent=2))


if __name__ == "__main__":
    main()
