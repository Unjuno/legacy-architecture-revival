#!/usr/bin/env python3
"""Independent integrity replay for one-shot controlled-property timings.

Consumes only saved worlds, predictions, and raw timing records. It validates
paired world/route/Q-cell coverage against the predictions and recomputes each
full-path duration and descriptive throughput from component nanoseconds.
It does not measure runtime or adjudicate bootstrap confidence intervals.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

COMPONENTS = {
    "A": {"raw_parse_ns", "lexical_graph_ns", "query_ns", "answer_decode_ns"},
    "B": {"tokenization_ns", "encoder_ns", "head_decode_ns", "graph_compile_ns", "query_ns", "answer_decode_ns"},
    "C": {"ingestion_ns", "validation_compile_ns", "query_serving_ns", "answer_decode_ns"},
    "D": {"tokenization_ns", "teacher_inference_ns", "answer_decode_ns"},
    "E": {"graph_index_ns", "query_serving_ns", "answer_decode_ns"},
    "F": {"tokenization_ns", "lightweight_encoder_ns", "head_decode_ns", "graph_compile_ns", "query_ns", "answer_decode_ns"},
    "G": {"feature_build_ns", "mlp_inference_ns", "answer_decode_ns"},
    "O": {"oracle_graph_ns", "query_ns", "answer_decode_ns"},
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: expected object")
            rows.append(row)
    return rows


def verify(worlds: list[dict], predictions: list[dict], records: list[dict]) -> dict:
    errors: Counter[str] = Counter()
    partitions = {world.get("partition") for world in worlds}
    if len(partitions) != 1 or next(iter(partitions), None) not in {"development", "confirmation"}:
        errors["evaluation_worlds_must_have_one_registered_partition"] += 1
    partition = next(iter(partitions), None) if len(partitions) == 1 else None
    world_map = {}
    for world in worlds:
        wid = world.get("world_id")
        if not isinstance(wid, str) or wid in world_map:
            errors["world_id_missing_or_duplicate"] += 1
        else:
            world_map[wid] = world

    expected: dict[tuple[str, str, str], int] = Counter()
    for row in predictions:
        wid, route, cell = row.get("world_id"), row.get("route"), str(row.get("cell", "all"))
        if not isinstance(wid, str) or wid not in world_map or not isinstance(route, str) or route not in COMPONENTS:
            errors["prediction_identity_invalid"] += 1
            continue
        expected[(wid, route, cell)] += 1

    seen = set()
    summaries: dict[tuple[str, str], dict] = defaultdict(lambda: {"answers": 0, "elapsed_wall_ns": 0, "elapsed_cpu_ns": 0, "worlds": 0})
    per_world = []
    for row in records:
        wid, route = row.get("world_id"), row.get("route")
        cell = str(row.get("cell", "all"))
        key = (wid, route, cell)
        if not isinstance(wid, str) or wid not in world_map or route not in COMPONENTS:
            errors["timing_identity_invalid"] += 1
            continue
        if key in seen:
            errors["duplicate_timing_record"] += 1
            continue
        seen.add(key)
        if key not in expected:
            errors["timing_without_prediction_group"] += 1
            continue
        components = row.get("components_ns")
        if not isinstance(components, dict) or set(components) != COMPONENTS[route]:
            errors[f"component_inventory_invalid:{route}"] += 1
            continue
        if any(type(v) is not int or v < 0 for v in components.values()):
            errors["component_value_invalid"] += 1
            continue
        wall = row.get("elapsed_wall_ns")
        cpu = row.get("elapsed_cpu_ns")
        answer_count = row.get("answer_count")
        if type(wall) is not int or wall <= 0 or type(cpu) is not int or cpu <= 0:
            errors["elapsed_duration_invalid"] += 1
            continue
        if type(answer_count) is not int or answer_count != expected[key]:
            errors["answer_count_mismatch"] += 1
            continue
        if sum(components.values()) != wall:
            errors["component_sum_mismatch"] += 1
            continue
        world = world_map[wid]
        seed = world.get("seed")
        partition = world.get("partition")
        if type(seed) is not int or partition not in {"development", "confirmation"}:
            errors["world_seed_partition_invalid"] += 1
            continue
        summary = summaries[(route, cell)]
        summary["answers"] += answer_count
        summary["elapsed_wall_ns"] += wall
        summary["elapsed_cpu_ns"] += cpu
        summary["worlds"] += 1
        per_world.append({
            "world_id": wid, "seed": seed, "partition": partition,
            "route": route, "cell": cell, "answers": answer_count,
            "elapsed_wall_ns": wall, "elapsed_cpu_ns": cpu,
            "scale_entities": world.get("scale", {}).get("entities"),
        })
    for key, count in expected.items():
        if key not in seen:
            errors["missing_timing_record"] += 1

    grouped = {}
    for (route, cell), value in sorted(summaries.items()):
        grouped[f"{route}|{cell}"] = {
            **value,
            "answers_per_second": value["answers"] * 1e9 / value["elapsed_wall_ns"] if value["elapsed_wall_ns"] else None,
        }
    return {
        "status": "PASS" if not errors and len(seen) == len(expected) else "FAIL",
        "scope": "saved timing integrity replay; no runtime measurement or hypothesis adjudication",
        "partition": partition,
        "expected_routes": sorted({row.get("route") for row in predictions if isinstance(row.get("route"), str)}),
        "prediction_group_count": len(expected), "timing_record_count": len(seen),
        "worlds_path_sha256": None, "predictions_path_sha256": None, "timing_records_sha256": None,
        "route_cells": grouped, "per_world": sorted(per_world, key=lambda x: (x["seed"], x["world_id"], x["route"], x["cell"])),
        "errors": dict(sorted(errors.items())),
        "bootstrap_status": "NOT_COMPUTED; use preregistered paired seed/world bootstrap in independent adjudicator",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", required=True, type=Path)
    parser.add_argument("--predictions", required=True, type=Path)
    parser.add_argument("--timing-records", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    report = verify(read_jsonl(args.worlds), read_jsonl(args.predictions), read_jsonl(args.timing_records))
    report["worlds_path_sha256"] = sha256(args.worlds)
    report["predictions_path_sha256"] = sha256(args.predictions)
    report["timing_records_sha256"] = sha256(args.timing_records)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "timing_records": report["timing_record_count"], "errors": report["errors"]}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
