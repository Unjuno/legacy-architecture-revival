#!/usr/bin/env python3
"""Synthetic mechanics fixture for independent extraction-triple replay."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "scripts/verify_controlled_property_extractions.py"
WORLD = {
    "world_id": "extract_fixture_0",
    "seed": 909090,
    "partition": "train",
    "inputs": {"story": ["entity_00 belongs to class category_00.", "category_00 has trait value_00."]},
    "annotations": {"facts": [
        {"input_index": 0, "relation": "instance_of", "subject": "entity_00", "object": "category_00"},
        {"input_index": 1, "relation": "has_property", "subject": "category_00", "object": "value_00"},
    ]},
}
VALID = [
    {"world_id": "extract_fixture_0", "input_index": 0, "route": "fixture", "status": "ok", "relation": "instance_of", "subject": "entity_00", "object": "category_00"},
    {"world_id": "extract_fixture_0", "input_index": 1, "route": "fixture", "status": "ok", "relation": "has_property", "subject": "category_00", "object": "value_00"},
]


def invoke(rows: list[dict], work: Path, name: str) -> dict:
    world_path = work / f"{name}_world.jsonl"
    prediction_path = work / f"{name}_predictions.jsonl"
    report_path = work / f"{name}_report.json"
    world_path.write_text(json.dumps(WORLD) + "\n", encoding="utf-8")
    prediction_path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    result = subprocess.run([sys.executable, str(VERIFIER), "--worlds", str(world_path), "--extractions", str(prediction_path), "--report", str(report_path)], cwd=ROOT, capture_output=True, text=True)
    report = json.loads(report_path.read_text())
    report["returncode"] = result.returncode
    return report


def main() -> int:
    cases = {}
    with tempfile.TemporaryDirectory(prefix="property_extraction_replay_") as temp_name:
        work = Path(temp_name)
        exact = invoke(VALID, work, "exact")
        exact_route = exact["routes"]["fixture"]
        cases["exact_graph"] = {"pass": exact["status"] == "PASS" and exact_route["micro_f1"] == 1.0 and exact_route["graph_exact_worlds"] == 1, "report": exact_route}

        wrong = [dict(VALID[0], relation="has_property"), VALID[1]]
        wrong_report = invoke(wrong, work, "wrong_triple")
        wrong_route = wrong_report["routes"]["fixture"]
        cases["wrong_triple_counted_as_quality_error"] = {
            "pass": wrong_report["status"] == "PASS" and wrong_route["true_positive"] == 1 and wrong_route["false_positive"] == 1 and wrong_route["false_negative"] == 1 and wrong_route["graph_exact_worlds"] == 0,
            "report": wrong_route,
        }

        parse_error = [VALID[0], {"world_id": "extract_fixture_0", "input_index": 1, "route": "fixture", "status": "parse_error", "raw_output_sha256": "a" * 64}]
        parse_report = invoke(parse_error, work, "parse_error")
        parse_route = parse_report["routes"]["fixture"]
        cases["parse_error_is_false_negative"] = {"pass": parse_report["status"] == "PASS" and parse_route["parse_errors"] == 1 and parse_route["false_negative"] == 1 and parse_route["graph_exact_worlds"] == 0, "report": parse_route}

        missing_report = invoke(VALID[:1], work, "missing_input")
        cases["missing_fact_input_rejected"] = {"pass": missing_report["status"] == "FAIL" and "missing_extraction_input" in missing_report["integrity_errors"], "errors": missing_report["integrity_errors"]}

    passed = all(case["pass"] for case in cases.values())
    result = {"status": "PASS_MECHANICS_ONLY" if passed else "FAIL_MECHANICS", "scope": "temporary two-fact synthetic world; no model or registered data", "cases": cases}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
