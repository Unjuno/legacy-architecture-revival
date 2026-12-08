#!/usr/bin/env python3
"""Temporary mechanics fixture for the independent prediction replay tool."""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "scripts/verify_controlled_property_predictions.py"


def fixture_world() -> dict:
    return {
        "schema_version": 1,
        "study_id": "mechanics_fixture_only",
        "world_id": "fixture_world_00",
        "seed": 909090,
        "partition": "train",
        "scale": {"entities": 1, "categories": 1, "values": 1},
        "inputs": {
            "story": ["entity_00 belongs to class category_00.", "category_00 has trait value_00."],
            "questions": [{"query_id": "q_entity_00", "text": "Which trait does entity_00 inherit?"}],
        },
        "annotations": {
            "facts": [
                {"fact_id": "f000", "input_index": 0, "relation": "instance_of", "subject": "entity_00", "object": "category_00"},
                {"fact_id": "f001", "input_index": 1, "relation": "has_property", "subject": "category_00", "object": "value_00"},
            ],
            "answers": [{"query_id": "q_entity_00", "entity": "entity_00", "answer": "value_00", "support_fact_ids": ["f000", "f001"]}],
        },
    }


def invoke(world: dict, predictions: list[dict], work: Path, label: str) -> tuple[bool, dict]:
    worlds_path = work / f"{label}_worlds.jsonl"
    predictions_path = work / f"{label}_predictions.jsonl"
    report_path = work / f"{label}_report.json"
    worlds_path.write_text(json.dumps(world) + "\n", encoding="utf-8")
    predictions_path.write_text("".join(json.dumps(row) + "\n" for row in predictions), encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(VERIFIER), "--worlds", str(worlds_path), "--predictions", str(predictions_path), "--report", str(report_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {"errors": {"no_report": 1}}
    report["returncode"] = proc.returncode
    report["stderr"] = proc.stderr[-1000:]
    return proc.returncode == 0 and report.get("status") == "PASS", report


def main() -> int:
    world = fixture_world()
    good = {"world_id": "fixture_world_00", "query_id": "q_entity_00", "route": "fixture_marker", "answer": "value_00"}
    cases = {}
    with tempfile.TemporaryDirectory(prefix="property_prediction_replay_") as temp:
        work = Path(temp)
        valid, report = invoke(copy.deepcopy(world), [good], work, "valid")
        cases["valid_two_edge_path"] = {"pass": valid, "accuracy": report.get("accuracy"), "errors": report.get("errors", {})}

        changed = dict(good, answer="value_99")
        ok, report = invoke(copy.deepcopy(world), [changed], work, "changed_answer")
        cases["changed_answer"] = {"accepted_as_model_error": ok and report.get("accuracy") == 0.0, "accuracy": report.get("accuracy"), "errors": report.get("errors", {})}

        bad_world = copy.deepcopy(world)
        bad_world["annotations"]["answers"][0]["support_fact_ids"] = ["f001", "f000"]
        ok, report = invoke(bad_world, [good], work, "wrong_proof_order")
        cases["wrong_proof_order"] = {"rejected": not ok, "errors": report.get("errors", {})}

        ok, report = invoke(copy.deepcopy(world), [good, good], work, "duplicate_row")
        cases["duplicate_prediction"] = {"rejected": not ok, "errors": report.get("errors", {})}

        ok, report = invoke(copy.deepcopy(world), [], work, "missing_row")
        cases["missing_prediction"] = {"rejected": not ok, "errors": report.get("errors", {})}

        unknown = dict(good, query_id="q_entity_99")
        ok, report = invoke(copy.deepcopy(world), [unknown], work, "unknown_query")
        cases["unknown_query"] = {"rejected": not ok, "errors": report.get("errors", {})}

        wrong_world = dict(good, world_id="fixture_world_other")
        ok, report = invoke(copy.deepcopy(world), [wrong_world], work, "wrong_world")
        cases["wrong_world"] = {"rejected": not ok, "errors": report.get("errors", {})}

    required = ["wrong_proof_order", "duplicate_prediction", "missing_prediction", "unknown_query", "wrong_world"]
    status = "PASS_MECHANICS_ONLY" if cases["valid_two_edge_path"]["pass"] and cases["changed_answer"]["accepted_as_model_error"] and all(cases[name]["rejected"] for name in required) else "FAIL_MECHANICS"
    result = {"status": status, "scope": "temporary one-world mechanics fixture; no registered examples or model outputs", "cases": cases}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if status == "PASS_MECHANICS_ONLY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
