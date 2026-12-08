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
        "H1_B_mean_accuracy": sum(accuracies) / 5, "H1_B_seed_accuracy": accuracies,
        "H2_D_mean_accuracy": .97, "H2_D_seed_accuracy": [.96, .97, .98, .96, .98],
        "H3_pair_coverage_pass": True, "H3_timing_coverage_pass": True,
    }
    decision = policy.decide_confirmation_eligibility(dev)
    lane_specific = decision["lanes"]["H1"]["status"] == "NOT_RUN" and decision["lanes"]["H2"]["status"] == "ELIGIBLE" and decision["lanes"]["H3"]["status"] == "ELIGIBLE"
    blocked = dict(dev, timing_replay_pass=False)
    global_block = policy.decide_confirmation_eligibility(blocked)["confirmation_dataset_generation_allowed"] is False
    cases = {"extract_seed_metrics": case_extraction, "preserve_lane_independence": lane_specific, "global_failure_blocks_all": global_block}
    return {"status": "PASS_MECHANICS_ONLY" if all(cases.values()) else "FAIL_MECHANICS", "cases": cases,
            "scope": "synthetic replay summaries only; no registered data or model outputs"}


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, sort_keys=True))
