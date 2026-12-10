#!/usr/bin/env python3
"""Verify frozen R15b traces and compare final state with a separate oracle."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.shruti_r15b.independent_oracle import final_state


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--observed", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    rows = [json.loads(line) for line in args.observed.read_text().splitlines() if line.strip()]
    counts = {}
    for row in rows:
        counts[row.get("case_id")] = counts.get(row.get("case_id"), 0) + 1
    by_id = {row.get("case_id"): row for row in rows}
    expected_ids = {case["id"] for case in manifest["cases"]}
    result_rows = []
    for case in manifest["cases"]:
        observed = by_id.get(case["id"])
        trace_ok = observed is not None and observed.get("events") == case["expected_events"]
        final_oracle = final_state(case)
        final_matches_manifest = final_oracle == case["expected_final"]
        final_matches_observed = observed is not None and observed.get("final") == final_oracle
        result_rows.append({
            "case_id": case["id"],
            "trace_match": trace_ok,
            "oracle_final": final_oracle,
            "manifest_final_match": final_matches_manifest,
            "observed_final_match": final_matches_observed,
            "status": "PASS" if trace_ok and final_matches_manifest and final_matches_observed else "FAIL",
        })
    missing = sorted(expected_ids - set(by_id))
    extra = sorted(set(by_id) - expected_ids)
    duplicate = sorted(case_id for case_id, n in counts.items() if n > 1)
    passed = sum(item["status"] == "PASS" for item in result_rows)
    report = {
        "manifest_version": manifest["version"],
        "registered_cases": len(manifest["cases"]),
        "observed_rows": len(rows),
        "passed_cases": passed,
        "failed_cases": len(result_rows) - passed,
        "missing_cases": missing,
        "extra_cases": extra,
        "duplicate_cases": duplicate,
        "case_results": result_rows,
        "decision": "PASS_BOUNDED_EVENT_TRANSITIONS" if passed == len(result_rows) and not missing and not extra and not duplicate else "FAIL",
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("registered_cases", "observed_rows", "passed_cases", "failed_cases", "decision")}))
    if report["decision"] != "PASS_BOUNDED_EVENT_TRANSITIONS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
