#!/usr/bin/env python3
"""Synthetic unit checks for extracting dev seed accuracies and gate policy."""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


finalizer = load("scripts/finalize_controlled_property_gates.py", "gate_finalizer")
policy = load("experiments/controlled_property_inheritance/confirmation_eligibility.py", "eligibility")


def run():
    strata = {}
    for seed, correct, count in ((11, 9, 10), (22, 10, 10), (33, 8, 10), (44, 9, 10), (55, 10, 10)):
        strata[f"B|all|{seed}|development|16"] = {"correct": correct, "count": count}
    accuracies = finalizer.lane_seed_accuracy({"strata": strata}, "B")
    case_extraction = accuracies == [.9, 1.0, .8, .9, 1.0]
    dev = {
        "dataset_audit_pass": True, "prediction_replay_pass": True,
        "timing_replay_pass": True, "runner_source_audit_pass": True,
        "statistics_result_pass": True, "statistics_interval_coverage_pass": True,
        "H1_B_mean_accuracy": sum(accuracies) / 5, "H1_B_seed_accuracy": accuracies,
        "H2_D_mean_accuracy": .97, "H2_D_seed_accuracy": [.96, .97, .98, .96, .98],
        "H3_pair_coverage_pass": True, "H3_timing_coverage_pass": True,
    }
    decision = policy.decide_confirmation_eligibility(dev)
    lane_specific = decision["lanes"]["H1"]["status"] == "NOT_RUN" and decision["lanes"]["H2"]["status"] == "ELIGIBLE" and decision["lanes"]["H3"]["status"] == "ELIGIBLE"
    blocked = dict(dev, timing_replay_pass=False)
    global_block = policy.decide_confirmation_eligibility(blocked)["confirmation_dataset_generation_allowed"] is False
    missing_statistics_block = policy.decide_confirmation_eligibility(
        {key: value for key, value in dev.items() if not key.startswith("statistics_")}
    )["confirmation_dataset_generation_allowed"] is False
    intervals = lambda cells, field: {cell: {field: [-0.1, 0.1]} for cell in cells}
    speed_intervals = lambda cells: {cell: {"paired_speed_ratio_ci_95": [0.5, 1.5]} for cell in cells}
    complete_stats = {"status": "PASS", "estimands": {
        "H1_B_minus_A": intervals(["all"], "difference_ci_95"),
        "H2_C_minus_D": intervals(["1", "4", "16"], "difference_ci_95"),
        "H2_C_over_D_speed": speed_intervals(["1", "4", "16"]),
        "H3_E_minus_G_scale_16": intervals(["1", "4", "16"], "difference_ci_95"),
        "H3_E_over_G_speed_scale_16": speed_intervals(["1", "4", "16"]),
        "H3_E_minus_G_scale_64": intervals(["1", "16", "64"], "difference_ci_95"),
        "H3_E_over_G_speed_scale_64": speed_intervals(["1", "16", "64"]),
    }}
    interval_complete = finalizer.statistics_interval_coverage(complete_stats, set("ABCDEFG"))
    interval_missing_rejected = not finalizer.statistics_interval_coverage(
        {"status": "PASS", "estimands": {}}, set("ABCDEFG")
    )
    cases = {"extract_seed_metrics": case_extraction, "preserve_lane_independence": lane_specific,
             "global_failure_blocks_all": global_block, "missing_statistics_blocks_all": missing_statistics_block,
             "complete_interval_matrix_accepted": interval_complete,
             "incomplete_interval_matrix_rejected": interval_missing_rejected}
    return {"status": "PASS_MECHANICS_ONLY" if all(cases.values()) else "FAIL_MECHANICS", "cases": cases,
            "scope": "synthetic replay summaries only; no registered data or model outputs"}


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, sort_keys=True))
