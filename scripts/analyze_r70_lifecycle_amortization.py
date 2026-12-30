#!/usr/bin/env python3
"""Post-hoc, optimistic lifecycle break-even arithmetic for archived R70 cells.

This reads only saved training/runtime summaries. It does not reload models,
rescore data, or alter the registered H2/H3 decisions. Extraction time was not
recorded in R70; setting it to zero makes the reported break-even an optimistic
lower bound, not an estimate of the true deployment crossover.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import subprocess
from pathlib import Path


PROGRAMS = (6803, 6827, 6841)
SEEDS = (41, 53, 67)
QUERY_COUNTS = (128, 256)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", type=Path, default=Path("results/r70_new_program_20261206_r1"))
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    if args.output.exists():
        raise FileExistsError(f"refusing to overwrite: {args.output}")
    root = args.archive
    rows = []
    inputs = {}

    for program in PROGRAMS:
        base = root / "train" / f"program_{program}"
        teacher_path = base / "teacher" / "teacher_training.json"
        mlp_path = base / "mlp" / "mlp_training.json"
        teacher, mlp = read_json(teacher_path), read_json(mlp_path)
        inputs[str(teacher_path)] = sha256(teacher_path)
        inputs[str(mlp_path)] = sha256(mlp_path)

        for seed in SEEDS:
            teacher_fit_s = float(teacher["seeds"][str(seed)]["fit_seconds"])
            mlp_fit_s = float(mlp["seeds"][str(seed)]["fit_seconds"])
            if teacher_fit_s <= 0 or mlp_fit_s <= 0:
                raise ValueError(f"nonpositive fit time: program={program} seed={seed}")

            for q in QUERY_COUNTS:
                metrics_path = root / "confirmation_evaluation" / f"program_{program}_q{q}" / "metrics.json"
                metrics = read_json(metrics_path)
                inputs[str(metrics_path)] = sha256(metrics_path)
                marker = metrics["timing"][str(seed)]["marker"]
                mlp_timing = metrics["timing"][str(seed)]["mlp"]
                loads = metrics["loads_ms"][str(seed)]
                marker_p50_ms = float(marker["p50_ms"])
                mlp_p50_ms = float(mlp_timing["p50_ms"])
                marker_load_ms = float(loads["marker_ms"])
                mlp_load_ms = float(loads["mlp_ms"])
                serving_saving_ms = mlp_p50_ms - marker_p50_ms

                # For the H3-style comparison, the compiled marker table is
                # derived from an R-GCN teacher. Charge that teacher's fit to
                # marker creation, then subtract the direct MLP's fit cost.
                # Extraction time is unavailable and set to zero: optimistic.
                offline_delta_s_floor = teacher_fit_s - mlp_fit_s
                startup_delta_s = (marker_load_ms - mlp_load_ms) / 1000.0
                numerator_s = offline_delta_s_floor + startup_delta_s
                if serving_saving_ms <= 0:
                    break_even = None
                else:
                    break_even = max(0, math.ceil(numerator_s * 1000.0 / serving_saving_ms))

                rows.append({
                    "program_seed": program,
                    "model_seed": seed,
                    "query_count": q,
                    "teacher_fit_seconds": teacher_fit_s,
                    "direct_mlp_fit_seconds": mlp_fit_s,
                    "compiled_marker_extraction_seconds": None,
                    "assumed_extraction_seconds_for_floor": 0.0,
                    "offline_cost_delta_seconds_floor_marker_minus_mlp": offline_delta_s_floor,
                    "startup_load_delta_seconds_marker_minus_mlp": startup_delta_s,
                    "marker_full_path_p50_ms": marker_p50_ms,
                    "mlp_full_path_p50_ms": mlp_p50_ms,
                    "per_graph_cluster_request_saving_ms": serving_saving_ms,
                    "optimistic_break_even_cluster_requests_lower_bound": break_even,
                    "equivalent_individual_query_answers_lower_bound": None if break_even is None else break_even * q,
                    "status": "LOWER_BOUND_EXTRACTION_COST_UNMEASURED",
                })

    by_q = {}
    for q in QUERY_COUNTS:
        values = [r["optimistic_break_even_cluster_requests_lower_bound"] for r in rows if r["query_count"] == q]
        if any(v is None for v in values):
            raise ValueError(f"nonpositive per-query saving at Q={q}")
        by_q[str(q)] = {
            "cells": len(values),
            "minimum_cluster_requests": min(values),
            "median_cluster_requests": statistics.median(values),
            "maximum_cluster_requests": max(values),
            "median_individual_query_answers": statistics.median(values) * q,
        }

    result = {
        "study_id": "R70_POSTHOC_LIFECYCLE_AMORTIZATION",
        "status": "DESCRIPTIVE_LOWER_BOUND_ONLY",
        "r70_h2_h3_decision_changed": False,
        "data_rescored": False,
        "raw_predictions_reopened": False,
        "formula": "ceil(max(0, teacher_fit - direct_mlp_fit + marker_load - mlp_load) / (mlp_cluster_request_p50 - marker_cluster_request_p50))",
        "units": {"fit_and_load": "seconds", "per_cluster_request_latency": "milliseconds", "break_even": "graph-cluster workload requests"},
        "assumption": "R70 did not record rule-extraction wall time; extraction is set to zero, so each result is an optimistic lower bound.",
        "interpretation": "Each timed request is one complete graph-cluster workload containing Q queries; multiply requests by Q for equivalent individual query answers. This charges teacher fitting to creation of the compiled marker route and compares it with direct MLP fitting. It is a lifecycle scenario, not the registered serving-only H3 gate. It excludes corpus/data generation and other shared costs.",
        "break_even_by_query_density": by_q,
        "rows": rows,
        "input_sha256": inputs,
        "analysis_script_sha256": sha256(Path(__file__).resolve()),
        "git_head_at_analysis": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "break_even_by_query_density": by_q, "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
