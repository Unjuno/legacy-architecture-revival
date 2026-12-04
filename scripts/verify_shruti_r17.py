#!/usr/bin/env python3
"""Independent R17 manifest/output checker; does not import the runner."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def expected(case: dict, tick_period: int) -> dict:
    case_id = case.get("id")
    row = case.get("input", {})
    if case_id == "R17-short":
        return {"emit": bool(row.get("continuous_active_duration", -1) >= tick_period)}
    if case_id == "R17-full":
        qualifies = row.get("continuous_active_duration", -1) >= tick_period
        return {"emit": qualifies, "first_emission_tick": tick_period if qualifies else None}
    if case_id == "R17-width-pi" or case_id == "R17-width-comparable":
        return {
            "output_period": row.get("input_period"),
            "output_width": row.get("input_width"),
            "n_periods": row.get("n_periods"),
        }
    raise ValueError(f"unknown preregistered case: {case_id}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--observed", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    rows = [json.loads(line) for line in args.observed.read_text().splitlines() if line.strip()]
    registered = {case["id"]: case for case in manifest["cases"]}
    seen = {}
    duplicates = []
    for row in rows:
        cid = row.get("case_id")
        if cid in seen:
            duplicates.append(cid)
        seen[cid] = row
    missing = sorted(set(registered) - set(seen))
    extra = sorted(set(seen) - set(registered))
    checks = []
    for cid, case in registered.items():
        wanted = case["expected"]
        oracle = expected(case, manifest["parameters"]["pi_ticks"])
        actual = seen.get(cid, {}).get("observed")
        passed = actual == wanted == oracle
        checks.append({"case_id": cid, "manifest_expected": wanted, "oracle_expected": oracle,
                       "observed": actual, "pass": passed})
    failures = [row["case_id"] for row in checks if not row["pass"]]
    report = {
        "manifest_version": manifest["manifest_version"],
        "n_registered": len(registered), "n_observed": len(rows),
        "n_pass": sum(row["pass"] for row in checks), "n_fail": len(failures),
        "missing": missing, "extra": extra, "duplicates": duplicates,
        "failures": failures,
        "decision": "PASS_R17_BROAD_PULSE_MECHANICS" if not (failures or missing or extra or duplicates)
                   else "FAIL_R17_BROAD_PULSE_MECHANICS",
        "claim_boundary": manifest["claims_excluded"],
        "case_results": checks,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("n_registered", "n_observed", "n_pass", "n_fail", "decision")}))


if __name__ == "__main__":
    main()
