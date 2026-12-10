#!/usr/bin/env python3
"""Verify route- and H2-sample-scoped raw extraction coverage on generated fixtures."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.verify_controlled_property_extractions import h2_sample, verify


def load_generator():
    spec = importlib.util.spec_from_file_location("h2_scope_fixture_generator", ROOT / "scripts/generate_controlled_property_inheritance.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("fixture generator unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    generator = load_generator()
    worlds = [generator.build_world(11, "development", 16, index) for index in range(100)]
    selected = h2_sample(11, "development", 100)
    records = []
    for world in worlds:
        if world["world_index"] not in selected:
            continue
        raw = "\n".join("|".join((fact["relation"], fact["subject"], fact["object"])) for fact in world["annotations"]["facts"])
        records.append({"world_id": world["world_id"], "item_index": 0, "route": "C", "mode": "graph", "raw_output": raw})
    routes, groups = ["C", "D"], ["11:development"]
    valid = verify(worlds, records, routes, groups)
    expected = {world["world_id"] for world in worlds if world["world_index"] in selected}
    observed = {row["world_id"] for row in records}
    missing = verify(worlds, records[:-1], routes, groups)
    outside_row = dict(records[0], world_id=next(world["world_id"] for world in worlds if world["world_id"] not in expected))
    outside = verify(worlds, [*records, outside_row], routes, groups)
    cases = {
        "valid_c_only_on_frozen_five_world_h2_sample": {
            "pass": valid["status"] == "PASS" and observed == expected and valid["routes"]["C"]["scoped_world_count"] == 5 and valid["routes"]["C"]["graph_exact_worlds"] == 5,
            "status": valid["status"], "selected_worlds": len(selected), "reported_scope": valid["routes"].get("C", {}).get("scoped_world_count"),
        },
        "missing_sampled_c_record_rejected": {
            "pass": missing["status"] == "FAIL" and "missing_graph_records:C" in missing["integrity_errors"],
            "errors": missing["integrity_errors"],
        },
        "out_of_scope_c_record_rejected": {
            "pass": outside["status"] == "FAIL" and "extraction_outside_expected_scope" in outside["integrity_errors"],
            "errors": outside["integrity_errors"],
        },
    }
    report = {"status": "PASS_MECHANICS_ONLY" if all(case["pass"] for case in cases.values()) else "FAIL_MECHANICS",
              "scope": "one synthetic seed-11 development group of 100 small worlds; synthetic gold strings exercise replay scope only; no model or registered run",
              "cases": cases}
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS_MECHANICS_ONLY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
