#!/usr/bin/env python3
"""Post-hoc paired-seed comparison of R21c/R21d timing ratios.

This is descriptive repeat-run analysis on the same deterministic graph inputs,
not a preregistered decision, new task sample, or H1/H2/H3 estimate.
"""
from __future__ import annotations
import argparse
import json
import random
import statistics
from pathlib import Path

DRAWS = 20_000
BOOTSTRAP_SEED = 20261210

def load(path: Path) -> dict[int, list[float]]:
    rows = json.loads(path.read_text())
    out: dict[int, list[float]] = {}
    for row in rows:
        ratio = statistics.median(row["Q0_reps_ns"]) / statistics.median(row["M0_reps_ns"])
        out.setdefault(row["seed"], []).append(ratio)
    return {seed: values for seed, values in out.items()}

def run(old_path: Path, new_path: Path, output: Path) -> dict:
    old, new = load(old_path), load(new_path)
    if old.keys() != new.keys() or len(old) != 10:
        raise ValueError("expected the same ten paired seed clusters")
    seeds = sorted(old)
    old_cluster = {s: statistics.mean(old[s]) for s in seeds}
    new_cluster = {s: statistics.mean(new[s]) for s in seeds}
    deltas = [new_cluster[s] - old_cluster[s] for s in seeds]
    rng = random.Random(BOOTSTRAP_SEED)
    draws = [statistics.mean(rng.choice(deltas) for _ in deltas) for _ in range(DRAWS)]
    draws.sort()
    ci = [draws[round((DRAWS - 1) * q)] for q in (.025, .975)]
    report = {
        "status": "EXPLORATORY_POST_HOC_PAIRED_SEED_DELTA_NOT_REGISTERED_DECISION",
        "estimand": "R21d minus R21c per-seed mean of per-graph median(Q0 full-route time)/median(M0 full-route time)",
        "mean_paired_delta": statistics.mean(deltas), "seed_cluster_bootstrap_ci95": ci,
        "seed_clusters": len(seeds), "bootstrap_draws": DRAWS, "bootstrap_seed": BOOTSTRAP_SEED,
        "by_seed": [{"seed":s,"r21c_ratio":old_cluster[s],"r21d_ratio":new_cluster[s],"delta":new_cluster[s]-old_cluster[s]} for s in seeds],
        "limitations": [
            "R21c and R21d reuse the exact same 60 generated graph inputs; this is a paired timing-repeat comparison, not independent task data.",
            "The resampling interval reflects variation across ten graph-seed clusters, not variation across independently provisioned hosts or repeated environment instances.",
            "The analysis was added after observing the preregistered R21d summary and is exploratory; it changes no registered decision or threshold.",
            "The CPU model and virtualization label match the original R21c report, and physical host identity, governor and load are unknown.",
        ],
        "source_metrics": {"r21c":str(old_path),"r21d":str(new_path)},
    }
    if output.exists(): raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="by_seed"},indent=2))
    return report

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--r21c",type=Path,required=True)
    p.add_argument("--r21d",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    run(a.r21c,a.r21d,a.output)
