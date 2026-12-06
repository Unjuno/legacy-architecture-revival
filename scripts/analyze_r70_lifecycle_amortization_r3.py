#!/usr/bin/env python3
"""Correct R70 lifecycle diagnostic using extraction timings already archived.

Reads only archived training/extraction/metric summaries. It does not load a
checkpoint, open prediction rows, regenerate data, or rescore any examples.
The extractor measured the complete batch for all three teacher seeds, not
per-seed time. Charging that whole batch to a single seed is reported as a
conservative scenario; zero is retained as the lower scenario.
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


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def summary(values: list[int], q: int) -> dict:
    return {
        "cells": len(values),
        "minimum_cluster_requests": min(values),
        "median_cluster_requests": statistics.median(values),
        "maximum_cluster_requests": max(values),
        "median_individual_query_answers": statistics.median(values) * q,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", type=Path, default=Path("results/r70_new_program_20261206_r1"))
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    if args.output.exists():
        raise FileExistsError(f"refusing to overwrite: {args.output}")

    root = args.archive
    rows = []
    hashes: dict[str, str] = {}
    extraction_by_program = {}
    for program in PROGRAMS:
        base = root / "train" / f"program_{program}"
        training_path = base / "teacher" / "teacher_training.json"
        mlp_path = base / "mlp" / "mlp_training.json"
        extraction_path = base / "extraction" / "extracted_rules.json"
        extraction_audit_path = base / "extraction_audit.json"
        training, mlp, extraction = load(training_path), load(mlp_path), load(extraction_path)
        extraction_audit = load(extraction_audit_path)
        hashes.update({str(p): sha(p) for p in (training_path, mlp_path, extraction_path, extraction_audit_path)})
        ext_s = float(extraction["extraction_wall_seconds"])
        if ext_s < 0 or extraction_audit.get("status") != "PASS":
            raise ValueError(f"invalid extraction provenance for program {program}")
        if set(extraction["seeds"]) != {str(seed) for seed in SEEDS}:
            raise ValueError(f"seed coverage mismatch for program {program}")
        for seed in SEEDS:
            saved_table = base / "extraction" / "runtime_tables" / f"rules_seed{seed}.json"
            if sha(saved_table) != extraction["seeds"][str(seed)]["runtime_table_sha256"]:
                raise ValueError(f"runtime table hash mismatch: {saved_table}")
            hashes[str(saved_table)] = sha(saved_table)
        extraction_by_program[program] = ext_s

        for seed in SEEDS:
            teacher_fit = float(training["seeds"][str(seed)]["fit_seconds"])
            mlp_fit = float(mlp["seeds"][str(seed)]["fit_seconds"])
            for q in QUERY_COUNTS:
                metrics_path = root / "confirmation_evaluation" / f"program_{program}_q{q}" / "metrics.json"
                metrics = load(metrics_path)
                hashes[str(metrics_path)] = sha(metrics_path)
                timing = metrics["timing"][str(seed)]
                loads = metrics["loads_ms"][str(seed)]
                marker_ms = float(timing["marker"]["p50_ms"])
                teacher_ms = float(timing["teacher"]["p50_ms"])
                mlp_ms = float(timing["mlp"]["p50_ms"])
                marker_load_s = float(loads["marker_ms"]) / 1000
                teacher_load_s = float(loads["teacher_ms"]) / 1000
                mlp_load_s = float(loads["mlp_ms"]) / 1000
                marker_mlp_saving_ms = mlp_ms - marker_ms
                teacher_marker_saving_ms = teacher_ms - marker_ms
                if min(marker_mlp_saving_ms, teacher_marker_saving_ms) <= 0:
                    raise ValueError(f"nonpositive serving saving: program={program}, seed={seed}, Q={q}")

                # H3 lifecycle comparison: teacher fitting plus compiled route
                # against direct MLP fitting. `ext_s` is measured for the
                # batch of all three teacher seeds, so charge the full batch
                # to one deployed seed for a conservative upper scenario.
                h3_base_delta_s = teacher_fit - mlp_fit + marker_load_s - mlp_load_s
                h3_zero_ext = max(0, math.ceil(h3_base_delta_s * 1000 / marker_mlp_saving_ms))
                h3_full_batch = max(0, math.ceil((h3_base_delta_s + ext_s) * 1000 / marker_mlp_saving_ms))

                # H2 marginal lifecycle comparison: teacher fitting is common
                # and cancels. Compare marker-table extraction with teacher
                # route serving; saved extraction is a three-seed batch.
                h2_startup_delta_s = marker_load_s - teacher_load_s
                h2_zero_ext = max(0, math.ceil(h2_startup_delta_s * 1000 / teacher_marker_saving_ms))
                h2_full_batch = max(0, math.ceil((h2_startup_delta_s + ext_s) * 1000 / teacher_marker_saving_ms))

                rows.append({
                    "program_seed": program,
                    "model_seed": seed,
                    "query_count": q,
                    "teacher_fit_seconds": teacher_fit,
                    "direct_mlp_fit_seconds": mlp_fit,
                    "recorded_extraction_seconds_all_three_seeds": ext_s,
                    "per_seed_extraction_seconds": None,
                    "marker_full_path_p50_ms": marker_ms,
                    "teacher_full_path_p50_ms": teacher_ms,
                    "mlp_full_path_p50_ms": mlp_ms,
                    "marker_mlp_per_cluster_saving_ms": marker_mlp_saving_ms,
                    "teacher_marker_per_cluster_saving_ms": teacher_marker_saving_ms,
                    "H3_zero_extraction_break_even_cluster_requests": h3_zero_ext,
                    "H3_full_three_seed_extraction_charged_per_seed_cluster_requests": h3_full_batch,
                    "H2_zero_extraction_break_even_cluster_requests": h2_zero_ext,
                    "H2_full_three_seed_extraction_batch_charged_cluster_requests": h2_full_batch,
                    "request_unit": "one graph-cluster workload containing Q queries",
                })

    by_q = {}
    for q in QUERY_COUNTS:
        subset = [r for r in rows if r["query_count"] == q]
        by_q[str(q)] = {
            "H3_zero_extraction_lower_scenario": summary([r["H3_zero_extraction_break_even_cluster_requests"] for r in subset], q),
            "H3_full_three_seed_batch_per_seed_conservative_scenario": summary([r["H3_full_three_seed_extraction_charged_per_seed_cluster_requests"] for r in subset], q),
            "H2_zero_extraction_lower_scenario": summary([r["H2_zero_extraction_break_even_cluster_requests"] for r in subset], q),
            "H2_full_three_seed_batch_conservative_scenario": summary([r["H2_full_three_seed_extraction_batch_charged_cluster_requests"] for r in subset], q),
        }

    result = {
        "study_id": "R70_POSTHOC_LIFECYCLE_AMORTIZATION_CORRECTION_R3",
        "status": "DESCRIPTIVE_CORRECTED_EXTRACTION_SENSITIVITY",
        "supersedes": "results/r70_lifecycle_amortization_20261206_r2/summary.json for extraction-cost interpretation only",
        "r70_registered_H2_H3_decisions_changed": False,
        "confirmation_data_rescored": False,
        "prediction_rows_opened": False,
        "extraction_source": "R70 archived extraction/extracted_rules.json; extraction_wall_seconds records one batch that produces all three seed tables per program",
        "per_seed_extraction_time": "not separately recorded; report zero-cost scenario and full-batch-charged conservative scenario, not a fabricated per-seed point estimate",
        "H3_formula": "ceil(max(0, teacher_fit - direct_mlp_fit + marker_load - mlp_load + extraction_charge) / (mlp_cluster_p50 - marker_cluster_p50))",
        "H2_formula": "ceil(max(0, marker_load - teacher_load + extraction_charge) / (teacher_cluster_p50 - marker_cluster_p50)); teacher_fit cancels as a common cost",
        "units": {"fit_and_extraction": "seconds", "latency": "milliseconds per graph-cluster workload", "break_even": "cluster requests"},
        "extraction_seconds_by_program_three_seed_batch": {str(k): v for k, v in extraction_by_program.items()},
        "break_even_by_query_density": by_q,
        "rows": rows,
        "input_sha256": hashes,
        "analysis_script_sha256": sha(Path(__file__).resolve()),
        "git_head_at_analysis": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "break_even_by_query_density": by_q, "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
