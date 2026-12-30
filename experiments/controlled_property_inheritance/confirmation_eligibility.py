"""Lane-specific confirmation access policy for the preregistered study."""
from __future__ import annotations


def decide_confirmation_eligibility(development: dict) -> dict:
    """Apply development prerequisites without letting one hypothesis block another.

    Global integrity/source prerequisites gate every lane. H1 and H2 also have
    their registered representation/teacher adequacy checks. H3 has no accuracy
    or speed stopping threshold on development: its confirmatory run remains
    eligible when data, route-pair coverage, and timing replay are sound.
    """
    global_checks = (
        "dataset_audit_pass",
        "prediction_replay_pass",
        "timing_replay_pass",
        "runner_source_audit_pass",
        "statistics_result_pass",
        "statistics_interval_coverage_pass",
    )
    missing = [key for key in global_checks if key not in development]
    failed = [key for key in global_checks if key in development and development[key] is not True]
    if missing or failed:
        reason = "DEVELOPMENT_PREREQUISITE_MISSING" if missing else "DEVELOPMENT_INTEGRITY_OR_SOURCE_FAIL"
        lanes = {name: {"status": "NOT_RUN", "reason": reason} for name in ("H1", "H2", "H3")}
        return {
            "status": "BLOCKED",
            "confirmation_dataset_generation_allowed": False,
            "lanes": lanes,
            "missing_global_checks": missing,
            "failed_global_checks": failed,
        }

    lanes: dict[str, dict] = {}
    lanes["H1"] = _adequacy_lane(
        development, "H1_B", "H1_B_mean_accuracy", "H1_B_seed_accuracy", "NOT_RUN_INADEQUATE_DEVELOPMENT"
    )
    lanes["H2"] = _adequacy_lane(
        development, "H2_D", "H2_D_mean_accuracy", "H2_D_seed_accuracy", "NOT_RUN_INADEQUATE_TEACHER"
    )

    h3_missing = [key for key in ("H3_pair_coverage_pass", "H3_timing_coverage_pass") if key not in development]
    if h3_missing:
        lanes["H3"] = {"status": "NOT_RUN", "reason": "H3_DEVELOPMENT_COVERAGE_UNVERIFIED", "missing": h3_missing}
    elif development["H3_pair_coverage_pass"] is True and development["H3_timing_coverage_pass"] is True:
        lanes["H3"] = {"status": "ELIGIBLE", "reason": "H3_DEVELOPMENT_INTEGRITY_PASS; no outcome-based stop rule registered"}
    else:
        lanes["H3"] = {"status": "NOT_RUN", "reason": "H3_DEVELOPMENT_PAIR_OR_TIMING_COVERAGE_FAIL"}

    allowed = any(lane["status"] == "ELIGIBLE" for lane in lanes.values())
    return {
        "status": "ELIGIBLE_LANES_PRESENT" if allowed else "NO_ELIGIBLE_LANES",
        "confirmation_dataset_generation_allowed": allowed,
        "lanes": lanes,
        "policy": "lane-specific eligibility; do not score confirmation for blocked lanes",
    }


def _adequacy_lane(development: dict, route: str, mean_key: str, seed_key: str, failure_reason: str) -> dict:
    missing = [key for key in (mean_key, seed_key) if key not in development]
    if missing:
        return {"status": "NOT_RUN", "reason": f"{route}_ADEQUACY_UNVERIFIED", "missing": missing}
    mean = development[mean_key]
    per_seed = development[seed_key]
    if not isinstance(mean, (int, float)) or not 0 <= mean <= 1:
        return {"status": "NOT_RUN", "reason": f"{route}_MEAN_ACCURACY_INVALID"}
    if not isinstance(per_seed, list) or len(per_seed) != 5 or any(not isinstance(x, (int, float)) or not 0 <= x <= 1 for x in per_seed):
        return {"status": "NOT_RUN", "reason": f"{route}_SEED_ACCURACY_INVALID"}
    passed = mean >= 0.95 and min(per_seed) >= 0.90
    return {
        "status": "ELIGIBLE" if passed else "NOT_RUN",
        "reason": f"{route}_ADEQUACY_PASS" if passed else failure_reason,
        "mean_accuracy": float(mean),
        "per_seed_accuracy": [float(x) for x in per_seed],
    }
