#!/usr/bin/env python3
"""Data-free checks for lane-specific confirmation eligibility."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "experiments/controlled_property_inheritance/confirmation_eligibility.py"
SPEC = importlib.util.spec_from_file_location("confirmation_eligibility", MODULE)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load confirmation policy")
policy = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(policy)


def base() -> dict:
    return {
        "dataset_audit_pass": True,
        "prediction_replay_pass": True,
        "timing_replay_pass": True,
        "runner_source_audit_pass": True,
        "H1_B_mean_accuracy": 0.96,
        "H1_B_seed_accuracy": [0.95, 0.96, 0.97, 0.95, 0.97],
        "H2_D_mean_accuracy": 0.97,
        "H2_D_seed_accuracy": [0.95, 0.96, 0.98, 0.97, 0.99],
        "H3_pair_coverage_pass": True,
        "H3_timing_coverage_pass": True,
        "H3_dev_accuracy": 0.1,  # Deliberately poor score; no outcome-based H3 stop is registered.
    }


def run() -> dict:
    cases = {}
    all_pass = policy.decide_confirmation_eligibility(base())
    cases["all_prerequisites_pass"] = {
        "pass": all(all_pass["lanes"][h]["status"] == "ELIGIBLE" for h in ("H1", "H2", "H3")),
        "result": all_pass,
    }

    h1_fail_data = base()
    h1_fail_data["H1_B_mean_accuracy"] = 0.80
    h1_fail = policy.decide_confirmation_eligibility(h1_fail_data)
    cases["h1_adequacy_failure_does_not_block_h2_h3"] = {
        "pass": h1_fail["lanes"]["H1"]["status"] == "NOT_RUN" and h1_fail["lanes"]["H1"]["reason"] == "NOT_RUN_INADEQUATE_DEVELOPMENT" and all(h1_fail["lanes"][h]["status"] == "ELIGIBLE" for h in ("H2", "H3")),
        "result": h1_fail,
    }

    h2_fail_data = base()
    h2_fail_data["H2_D_seed_accuracy"] = [0.89, 0.96, 0.98, 0.97, 0.99]
    h2_fail = policy.decide_confirmation_eligibility(h2_fail_data)
    cases["h2_teacher_failure_does_not_block_h1_h3"] = {
        "pass": h2_fail["lanes"]["H2"]["status"] == "NOT_RUN" and h2_fail["lanes"]["H2"]["reason"] == "NOT_RUN_INADEQUATE_TEACHER" and all(h2_fail["lanes"][h]["status"] == "ELIGIBLE" for h in ("H1", "H3")),
        "result": h2_fail,
    }

    no_integrity_data = base()
    no_integrity_data["prediction_replay_pass"] = False
    no_integrity = policy.decide_confirmation_eligibility(no_integrity_data)
    cases["global_integrity_failure_blocks_all"] = {
        "pass": not no_integrity["confirmation_dataset_generation_allowed"] and all(no_integrity["lanes"][h]["status"] == "NOT_RUN" for h in ("H1", "H2", "H3")),
        "result": no_integrity,
    }

    no_h3_coverage_data = base()
    no_h3_coverage_data["H3_timing_coverage_pass"] = False
    no_h3_coverage = policy.decide_confirmation_eligibility(no_h3_coverage_data)
    cases["h3_timing_integrity_failure_blocks_h3"] = {
        "pass": no_h3_coverage["lanes"]["H3"]["status"] == "NOT_RUN" and no_h3_coverage["lanes"]["H1"]["status"] == "ELIGIBLE",
        "result": no_h3_coverage,
    }
    return {"status": "PASS_MECHANICS_ONLY" if all(c["pass"] for c in cases.values()) else "FAIL_MECHANICS", "scope": "synthetic gate inputs only; no data or model outcomes", "cases": cases}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
