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
        "partition": "development",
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


def fixture_world_scale16() -> dict:
    entities, categories, values = 16, 8, 8
    facts, story = [], []
    entity_fact_id, property_fact_id, category_value = {}, {}, {}
    for index in range(entities):
        entity, category = f"entity_{index:02d}", f"category_{index % categories:02d}"
        fact_id = f"f{len(facts):03d}"
        entity_fact_id[entity] = fact_id
        facts.append({"fact_id": fact_id, "input_index": len(facts), "relation": "instance_of", "subject": entity, "object": category})
        story.append(f"{entity} belongs to class {category}.")
    for index in range(categories):
        category, value = f"category_{index:02d}", f"value_{index:02d}"
        fact_id = f"f{len(facts):03d}"
        property_fact_id[category] = fact_id
        category_value[category] = value
        facts.append({"fact_id": fact_id, "input_index": len(facts), "relation": "has_property", "subject": category, "object": value})
        story.append(f"{category} has trait {value}.")
    order = [f"entity_{index:02d}" for index in range(entities)]
    questions, answers = [], []
    for entity in order:
        query_id = f"q_{entity}"
        category = f"category_{int(entity[-2:]) % categories:02d}"
        questions.append({"query_id": query_id, "text": f"Which trait does {entity} inherit?"})
        answers.append({"query_id": query_id, "entity": entity, "answer": category_value[category], "support_fact_ids": [entity_fact_id[entity], property_fact_id[category]]})
    return {
        "schema_version": 1, "study_id": "mechanics_fixture_only", "world_id": "fixture_scale16",
        "seed": 11, "partition": "development", "world_index": 0,
        "scale": {"entities": entities, "categories": categories, "values": values},
        "inputs": {"story": story, "questions": questions, "query_order": [q["query_id"] for q in questions]},
        "annotations": {"facts": facts, "answers": answers},
    }


def invoke(worlds: list[dict], predictions: list[dict], work: Path, label: str, routes: str = "A", h2_groups: str = "") -> tuple[bool, dict]:
    worlds_path = work / f"{label}_worlds.jsonl"
    predictions_path = work / f"{label}_predictions.jsonl"
    report_path = work / f"{label}_report.json"
    worlds_path.write_text("".join(json.dumps(world) + "\n" for world in worlds), encoding="utf-8")
    predictions_path.write_text("".join(json.dumps(row) + "\n" for row in predictions), encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(VERIFIER), "--worlds", str(worlds_path), "--predictions", str(predictions_path), "--report", str(report_path), "--expected-routes", routes, "--expected-h2-groups", h2_groups],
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
    good = {"world_id": "fixture_world_00", "query_id": "q_entity_00", "route": "A", "cell": "all", "answer": "value_00"}
    cases = {}
    with tempfile.TemporaryDirectory(prefix="property_prediction_replay_") as temp:
        work = Path(temp)
        valid, report = invoke([copy.deepcopy(world)], [good], work, "valid")
        cases["valid_two_edge_path"] = {"pass": valid, "accuracy": report.get("route_cells", {}).get("A|all", {}).get("accuracy"), "errors": report.get("errors", {})}

        paired_routes = [good, dict(good, route="B")]
        paired_ok, paired_report = invoke([copy.deepcopy(world)], paired_routes, work, "same_query_two_routes", "A,B")
        cases["same_query_scored_for_two_routes"] = {"pass": paired_ok and paired_report.get("prediction_count") == 2 and set(paired_report.get("routes", {})) == {"A", "B"}, "rows": paired_report.get("prediction_count"), "errors": paired_report.get("errors", {})}

        changed = dict(good, answer="value_99")
        ok, report = invoke([copy.deepcopy(world)], [changed], work, "changed_answer")
        accuracy = report.get("route_cells", {}).get("A|all", {}).get("accuracy")
        cases["changed_answer"] = {"accepted_as_model_error": ok and accuracy == 0.0, "accuracy": accuracy, "errors": report.get("errors", {})}

        bad_world = copy.deepcopy(world)
        bad_world["annotations"]["answers"][0]["support_fact_ids"] = ["f001", "f000"]
        ok, report = invoke([bad_world], [good], work, "wrong_proof_order")
        cases["wrong_proof_order"] = {"rejected": not ok, "errors": report.get("errors", {})}

        ok, report = invoke([copy.deepcopy(world)], [good, good], work, "duplicate_row")
        cases["duplicate_prediction"] = {"rejected": not ok, "errors": report.get("errors", {})}

        ok, report = invoke([copy.deepcopy(world)], [], work, "missing_row")
        cases["missing_prediction"] = {"rejected": not ok, "errors": report.get("errors", {})}

        unknown = dict(good, query_id="q_entity_99")
        ok, report = invoke([copy.deepcopy(world)], [unknown], work, "unknown_query")
        cases["unknown_query"] = {"rejected": not ok, "errors": report.get("errors", {})}

        wrong_world = dict(good, world_id="fixture_world_other")
        ok, report = invoke([copy.deepcopy(world)], [wrong_world], work, "wrong_world")
        cases["wrong_world"] = {"rejected": not ok, "errors": report.get("errors", {})}

        h3_world = fixture_world_scale16()
        h3_predictions = []
        order = h3_world["inputs"]["query_order"]
        for route in ("E", "G"):
            for q in (1, 4, 16):
                for query_id in order[:q]:
                    answer = next(row["answer"] for row in h3_world["annotations"]["answers"] if row["query_id"] == query_id)
                    h3_predictions.append({"world_id": h3_world["world_id"], "query_id": query_id, "route": route, "cell": str(q), "answer": answer})
        h3_ok, h3_report = invoke([h3_world], h3_predictions, work, "overlapping_q_cells", "E,G")
        expected_h3 = (1 + 4 + 16) * 2
        cases["overlapping_h3_q_cells_and_multiple_routes"] = {"pass": h3_ok and h3_report.get("prediction_count") == expected_h3, "expected_rows": expected_h3, "report_rows": h3_report.get("prediction_count"), "errors": h3_report.get("errors", {})}

        missing_h2_group_ok, missing_h2_group_report = invoke([], [], work, "missing_h2_group", "C,D", "11:development")
        cases["missing_declared_h2_input_group"] = {"rejected": not missing_h2_group_ok and "h2_scale_group_inventory_mismatch" in missing_h2_group_report.get("errors", {}), "errors": missing_h2_group_report.get("errors", {})}

    rejected_cases = ["wrong_proof_order", "duplicate_prediction", "missing_prediction", "unknown_query", "wrong_world", "missing_declared_h2_input_group"]
    passed = cases["valid_two_edge_path"]["pass"] and cases["same_query_scored_for_two_routes"]["pass"] and cases["changed_answer"]["accepted_as_model_error"] and all(cases[name]["rejected"] for name in rejected_cases) and cases["overlapping_h3_q_cells_and_multiple_routes"]["pass"]
    status = "PASS_MECHANICS_ONLY" if passed else "FAIL_MECHANICS"
    result = {"status": status, "scope": "temporary one-world mechanics fixture; no registered examples or model outputs", "cases": cases}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if status == "PASS_MECHANICS_ONLY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
