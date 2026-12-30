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
    "scale": {"entities": 2, "categories": 2, "values": 2},
    "inputs": {"story": ["e0", "e1", "c0", "c1"]},
    "annotations": {"facts": [
        {"input_index": 0, "relation": "instance_of", "subject": "entity_00", "object": "category_00"},
        {"input_index": 1, "relation": "instance_of", "subject": "entity_01", "object": "category_01"},
        {"input_index": 2, "relation": "has_property", "subject": "category_00", "object": "value_00"},
        {"input_index": 3, "relation": "has_property", "subject": "category_01", "object": "value_01"},
    ]},
}
VALID = [
    {"world_id": "extract_fixture_0", "item_index": 0, "route": "fixture", "mode": "factwise", "raw_output": "instance_of|entity_00|category_00"},
    {"world_id": "extract_fixture_0", "item_index": 1, "route": "fixture", "mode": "factwise", "raw_output": "instance_of|entity_01|category_01"},
    {"world_id": "extract_fixture_0", "item_index": 2, "route": "fixture", "mode": "factwise", "raw_output": "has_property|category_00|value_00"},
    {"world_id": "extract_fixture_0", "item_index": 3, "route": "fixture", "mode": "factwise", "raw_output": "has_property|category_01|value_01"},
]


def invoke(rows: list[dict], work: Path, name: str) -> dict:
    world_path = work / f"{name}_world.jsonl"
    prediction_path = work / f"{name}_predictions.jsonl"
    report_path = work / f"{name}_report.json"
    world_path.write_text(json.dumps(WORLD) + "\n", encoding="utf-8")
    prediction_path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    result = subprocess.run([sys.executable, str(VERIFIER), "--worlds", str(world_path), "--extractions", str(prediction_path), "--report", str(report_path)], cwd=ROOT, capture_output=True, text=True)
    if not report_path.exists():
        raise RuntimeError(f"verifier failed before producing report: rc={result.returncode}; stderr={result.stderr[-1200:]}")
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

        graph_text = "\n".join(row["raw_output"] for row in VALID)
        graph_record = [{"world_id": "extract_fixture_0", "item_index": 0, "route": "graph_fixture", "mode": "graph", "raw_output": graph_text}]
        graph_report = invoke(graph_record, work, "whole_graph")
        graph_route = graph_report["routes"]["graph_fixture"]
        cases["whole_graph_exact"] = {"pass": graph_report["status"] == "PASS" and graph_route["micro_f1"] == 1.0 and graph_route["graph_exact_worlds"] == 1, "report": graph_route}

        missing_graph_record = [{**graph_record[0], "raw_output": "\n".join(row["raw_output"] for row in VALID[:-1])}]
        missing_graph_report = invoke(missing_graph_record, work, "whole_graph_missing_line")
        missing_graph_route = missing_graph_report["routes"]["graph_fixture"]
        cases["whole_graph_missing_line_scored"] = {"pass": missing_graph_report["status"] == "PASS" and missing_graph_route["false_negative"] == 1 and missing_graph_route["graph_exact_worlds"] == 0, "report": missing_graph_route}

        wrong = [*VALID[:3], dict(VALID[3], raw_output="has_property|category_01|value_00")]
        wrong_report = invoke(wrong, work, "wrong_triple")
        wrong_route = wrong_report["routes"]["fixture"]
        cases["wrong_triple_counted_as_quality_error"] = {
            "pass": wrong_report["status"] == "PASS" and wrong_route["true_positive"] == 3 and wrong_route["false_positive"] == 1 and wrong_route["false_negative"] == 1 and wrong_route["graph_exact_worlds"] == 0,
            "report": wrong_route,
        }

        parse_error = [*VALID[:3], dict(VALID[3], raw_output="malformed")]
        parse_report = invoke(parse_error, work, "parse_error")
        parse_route = parse_report["routes"]["fixture"]
        cases["parse_error_is_false_negative"] = {"pass": parse_report["status"] == "PASS" and parse_route["parse_errors"] == 1 and parse_route["false_negative"] == 1 and parse_route["graph_exact_worlds"] == 0, "report": parse_route}

        missing_report = invoke(VALID[:-1], work, "missing_input")
        cases["missing_fact_input_rejected"] = {
            "pass": missing_report["status"] == "FAIL" and "missing_factwise_items:fixture" in missing_report["integrity_errors"],
            "errors": missing_report["integrity_errors"],
        }

    passed = all(case["pass"] for case in cases.values())
    result = {"status": "PASS_MECHANICS_ONLY" if passed else "FAIL_MECHANICS", "scope": "temporary four-fact synthetic world; no model or registered data", "cases": cases}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
