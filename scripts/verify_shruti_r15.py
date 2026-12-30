#!/usr/bin/env python3
"""Independent R15 archive verifier; deliberately does not import the simulator."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def oracle(case: dict, parameters: dict) -> dict:
    name = case["id"]
    if name.startswith("SA01"):
        return {"period": parameters["pi_ticks"], "width": parameters["omega_ticks"]}
    if name.startswith("SA02"):
        spans = [right - left for left, right in case["joint_intervals"]]
        return {"emit": max(spans, default=0) >= parameters["pi_ticks"]}
    if name.startswith("SA03"):
        return {"emit": len(case["active_input_offsets"]) != 0}
    if name.startswith("SA04"):
        left = case["target_interval"]
        right = case["inhibitor_interval"]
        return {"blocked": left[0] < right[1] and right[0] < left[1]}
    if name == "SA05-disabled":
        return {"select": case["target_ensemble"] in set(case["enabled_ensembles"])}
    if name.startswith("SA06"):
        survivors = []
        for candidate in case["candidate_phases"]:
            if candidate == case["selected_phase"]:
                survivors.append(candidate)
        return {"survivors": survivors}
    if name.startswith("SA07"):
        bindings = case["input_bindings"]
        stages = []
        if any(binding[0] is not None for binding in bindings):
            stages.append(1)
            if any(binding[1] is not None and binding[0] is not None for binding in bindings):
                stages.append(2)
        return {"selector_indices": stages}
    if name == "SA08-next-ensemble":
        return {"enabled_ensemble": int(case["completed_ensemble"]) + 1}
    if name in {"SA09-duplicate", "SA11-duplicate-after-allocation"}:
        slot = None
        for position, allocated in enumerate(case["allocated"], start=1):
            if allocated == case["incoming"]:
                slot = position
                break
        return {"route": slot}
    if name == "SA10-priority":
        allocation = []
        rejected = []
        for tuple_value in case["incoming"]:
            if tuple_value in allocation:
                continue
            if len(allocation) == case["k"]:
                rejected.append(tuple_value)
            else:
                allocation.append(tuple_value)
        return {
            "allocations": [[index, item] for index, item in enumerate(allocation, start=1)],
            "overflow": rejected,
        }
    raise AssertionError(f"unknown registered case: {name}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--observed", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    observed_rows = [json.loads(line) for line in args.observed.read_text().splitlines() if line.strip()]
    observed_by_id = {row["case_id"]: row for row in observed_rows}
    duplicate_ids = sorted({row["case_id"] for row in observed_rows if sum(other["case_id"] == row["case_id"] for other in observed_rows) > 1})
    details = []
    for case in manifest["cases"]:
        case_id = case["id"]
        expected = oracle(case, manifest["parameters"])
        recorded_expected = {key[9:]: val for key, val in case.items() if key.startswith("expected_")}
        observed = observed_by_id.get(case_id, {}).get("observed")
        simulator_match = observed == expected
        manifest_match = all(expected.get(key) == val for key, val in recorded_expected.items())
        details.append({
            "case_id": case_id,
            "assertion": case["assertion"],
            "oracle_expected": expected,
            "manifest_expected": recorded_expected,
            "simulator_observed": observed,
            "simulator_match": simulator_match,
            "manifest_match": manifest_match,
            "status": "PASS" if simulator_match and manifest_match else "FAIL",
        })
    extras = sorted(set(observed_by_id) - {case["id"] for case in manifest["cases"]})
    missing = sorted({case["id"] for case in manifest["cases"]} - set(observed_by_id))
    passed = sum(row["status"] == "PASS" for row in details)
    report = {
        "manifest_version": manifest["manifest_version"],
        "n_registered": len(manifest["cases"]),
        "n_observed": len(observed_rows),
        "n_pass": passed,
        "n_fail": len(details) - passed,
        "missing_cases": missing,
        "extra_cases": extras,
        "duplicate_cases": duplicate_ids,
        "case_results": details,
        "unscored": manifest["unscored"],
        "overall": "PASS_MECHANICS_ASSERTIONS" if passed == len(details) and not missing and not extras and not duplicate_ids else "FAIL_MECHANICS",
        "claim_boundary": manifest["claims_excluded"],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("n_registered", "n_observed", "n_pass", "n_fail", "overall")}))
    if report["overall"] != "PASS_MECHANICS_ASSERTIONS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
