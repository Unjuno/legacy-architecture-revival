#!/usr/bin/env python3
"""Post-hoc descriptive offline/serving break-even arithmetic for R40b.

Consumes only archived R40/R40b outputs. It does not rerun models or alter
the registered R40b H2 decision. Results are workload-specific point estimates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, median


ROOT = Path(__file__).resolve().parents[1]
R40 = ROOT / "results/r40_babi_task03_h1_h2_h3_20261205_r1"
R40B = ROOT / "results/r40b_h2_test_confirmation_20261206_r1"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text())


def read_route(path: Path):
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    out = args.output
    out.parent.mkdir(parents=True, exist_ok=True)

    r40_profile_path = R40 / "profile.json"
    r40b_profile_path = R40B / "profile.json"
    r40_profile = read_json(r40_profile_path)
    r40b_profile = read_json(r40b_profile_path)
    teacher_offline = float(
        r40_profile["offline_costs"]["D_train_teacher_inference_seconds"]
    )
    train_fit = r40_profile["offline_costs"]["fit_seconds_by_seed"]
    teacher_rows = read_route(R40B / "predictions_D.jsonl")
    teacher_lat = [float(row["latency_ns"]) / 1e9 for row in teacher_rows]
    teacher_wall = float(
        r40b_profile["route_results"]["D"]["worker_wall_seconds_including_startup"]
    )
    teacher_overhead = teacher_wall - sum(teacher_lat)
    teacher_mean = mean(teacher_lat)
    teacher_correct = sum(bool(row["correct"]) for row in teacher_rows)

    per_seed = {}
    for seed in ("4101", "4102", "4103"):
        route = f"C_seed{seed}"
        rows = read_route(R40B / f"predictions_{route}.jsonl")
        latency = [float(row["latency_ns"]) / 1e9 for row in rows]
        worker_wall = float(
            r40b_profile["route_results"][route]["worker_wall_seconds_including_startup"]
        )
        non_query_overhead = worker_wall - sum(latency)
        student_fit = float(train_fit[seed]["C"])
        serving_savings = teacher_mean - mean(latency)
        incremental_offline = teacher_offline + student_fit
        if serving_savings <= 0:
            break_even_total = None
            break_even_marginal = None
        else:
            # Solve offline + C overhead + N*C latency <= D overhead + N*D latency.
            signed_total = (
                incremental_offline + non_query_overhead - teacher_overhead
            ) / serving_savings
            break_even_total = max(0, math.ceil(signed_total))
            signed_fit_only = (
                student_fit + non_query_overhead - teacher_overhead
            ) / serving_savings
            break_even_marginal = max(0, math.ceil(signed_fit_only))
        per_seed[seed] = {
            "test_queries": len(rows),
            "student_correct": sum(bool(row["correct"]) for row in rows),
            "student_mean_measured_query_seconds": mean(latency),
            "student_median_measured_query_seconds": median(latency),
            "student_worker_non_query_overhead_seconds": non_query_overhead,
            "student_fit_seconds": student_fit,
            "teacher_mean_measured_query_seconds": teacher_mean,
            "teacher_median_measured_query_seconds": median(teacher_lat),
            "teacher_worker_non_query_overhead_seconds": teacher_overhead,
            "teacher_train_label_extraction_seconds": teacher_offline,
            "incremental_teacher_plus_student_offline_seconds": incremental_offline,
            "queries_to_break_even_including_teacher_label_extraction": break_even_total,
            "queries_to_break_even_excluding_teacher_label_extraction": break_even_marginal,
            "break_even_formula": "ceil((offline + C non-query overhead - D non-query overhead)/(D mean query - C mean query))",
        }

    report = {
        "status": "POSTHOC_DESCRIPTIVE_ONLY",
        "study_ids": ["R40", "R40b"],
        "does_not_change_registered_r40b_h2": "PASS",
        "scope": "One 200-story/1,000-query synthetic bAbI Task 3 test member, one CPU host; arithmetic on archived measurements only.",
        "teacher_test_correct": teacher_correct,
        "teacher_test_queries": len(teacher_rows),
        "teacher_train_label_extraction_seconds": teacher_offline,
        "per_seed": per_seed,
        "inputs": {
            str(p.relative_to(ROOT)): sha256(p)
            for p in [
                r40_profile_path,
                r40b_profile_path,
                R40B / "predictions_D.jsonl",
                *(R40B / f"predictions_C_seed{s}.jsonl" for s in ("4101", "4102", "4103")),
            ]
        },
        "limitations": [
            "The break-even values are post-hoc point estimates, not a preregistered decision gate or independent confirmation.",
            "One small synthetic test release and one CPU/backend do not support workload-general predictions.",
            "Teacher labeling cost is counted as incremental in the main scenario; the alternative excludes it only if those labels or teacher outputs already exist.",
            "Per-query sample timings are replay data from the already-scored test and are not used to tune models or gates.",
            "No energy, monetary cost, opportunity cost, maintenance cost, or model-development labor is included.",
        ],
    }
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(out), "status": report["status"], "per_seed": per_seed}, indent=2))


if __name__ == "__main__":
    main()
