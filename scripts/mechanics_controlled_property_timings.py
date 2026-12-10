#!/usr/bin/env python3
"""Temporary synthetic checks for the raw timing replay verifier."""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("timing_replay", ROOT / "scripts/verify_controlled_property_timings.py")
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot import timing replay verifier")
timing = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(timing)


def fixture():
    worlds = [{"world_id": "w1", "seed": 11, "partition": "development", "scale": {"entities": 16}}]
    predictions = [
        {"world_id": "w1", "route": "E", "cell": "1", "query_id": "q1"},
        {"world_id": "w1", "route": "G", "cell": "1", "query_id": "q1"},
    ]
    records = []
    for route in ("E", "G"):
        components = {key: 10 for key in timing.COMPONENTS[route]}
        records.append({"world_id": "w1", "route": route, "cell": "1", "components_ns": components,
                        "elapsed_wall_ns": sum(components.values()), "elapsed_cpu_ns": 20,
                        "answer_count": 1})
    return worlds, predictions, records


def run():
    worlds, predictions, records = fixture()
    valid = timing.verify(worlds, predictions, records)
    changed = [dict(records[0], elapsed_wall_ns=999), records[1]]
    mismatch = timing.verify(worlds, predictions, changed)
    missing = timing.verify(worlds, predictions, records[:1])
    duplicate = timing.verify(worlds, predictions, records + [records[0]])
    cases = {
        "valid_paired_timing_bundle": valid["status"] == "PASS" and valid["expected_routes"] == ["E", "G"] and valid["route_cells"]["E|1"]["answers_per_second"] == 1e9 / sum(records[0]["components_ns"].values()),
        "component_sum_mutation_rejected": "component_sum_mismatch" in mismatch["errors"],
        "missing_timing_rejected": "missing_timing_record" in missing["errors"],
        "duplicate_timing_rejected": "duplicate_timing_record" in duplicate["errors"],
    }
    return {"status": "PASS_MECHANICS_ONLY" if all(cases.values()) else "FAIL_MECHANICS", "cases": cases,
            "scope": "synthetic temporary records only; no model outputs or registered data"}


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, sort_keys=True))
