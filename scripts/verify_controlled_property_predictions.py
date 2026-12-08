#!/usr/bin/env python3
"""Independent prediction replay for controlled property-inheritance outputs.

The verifier deliberately does not import the experiment runtime, generator,
model wrappers, or score aggregation code. It derives the unique two-edge answer
from the archived fact annotations and validates prediction/query identity.
This checks saved predictions and metrics; it does not validate neural outputs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number}: expected an object")
            rows.append(value)
    return rows


def derive_world(world: dict) -> tuple[dict[str, str], dict[str, str], dict[str, dict]]:
    """Build independent symbol maps and query inventory from frozen records."""
    inputs = world.get("inputs")
    annotations = world.get("annotations")
    if not isinstance(inputs, dict) or not isinstance(annotations, dict):
        raise ValueError("world lacks inputs/annotations")
    story = inputs.get("story")
    questions = inputs.get("questions")
    facts = annotations.get("facts")
    answers = annotations.get("answers")
    if not all(isinstance(x, list) for x in (story, questions, facts, answers)):
        raise ValueError("world contains malformed story/query/annotation arrays")
    if len(facts) != len(story) or len(answers) != len(questions):
        raise ValueError("world fact/query annotations are not aligned")

    entity_category: dict[str, str] = {}
    category_value: dict[str, str] = {}
    fact_ids: set[str] = set()
    fact_by_relation_subject: dict[tuple[str, str], str] = {}
    for index, fact in enumerate(facts):
        if not isinstance(fact, dict) or fact.get("input_index") != index:
            raise ValueError("fact annotation index mismatch")
        fact_id = fact.get("fact_id")
        relation, subject, object_ = fact.get("relation"), fact.get("subject"), fact.get("object")
        if not isinstance(fact_id, str) or fact_id in fact_ids:
            raise ValueError("invalid or duplicate fact ID")
        fact_ids.add(fact_id)
        fact_by_relation_subject[(relation, subject)] = fact_id
        if story[index] == "":
            raise ValueError("empty fact text")
        if relation == "instance_of":
            if not isinstance(subject, str) or not subject.startswith("entity_") or not isinstance(object_, str) or not object_.startswith("category_"):
                raise ValueError("invalid instance_of types")
            if subject in entity_category:
                raise ValueError("duplicate entity assignment")
            entity_category[subject] = object_
        elif relation == "has_property":
            if not isinstance(subject, str) or not subject.startswith("category_") or not isinstance(object_, str) or not object_.startswith("value_"):
                raise ValueError("invalid has_property types")
            if subject in category_value:
                raise ValueError("duplicate category property")
            category_value[subject] = object_
        else:
            raise ValueError("unknown relation")

    query_map: dict[str, dict] = {}
    for question, answer in zip(questions, answers, strict=True):
        if not isinstance(question, dict) or not isinstance(answer, dict):
            raise ValueError("malformed query/answer record")
        query_id = question.get("query_id")
        text = question.get("text")
        match = re.fullmatch(r"Which trait does (entity_\d{2}) inherit\?", text) if isinstance(text, str) else None
        entity = match.group(1) if match else None
        if not isinstance(entity, str) or query_id != f"q_{entity}":
            raise ValueError("query surface text does not match the frozen query grammar")
        if not isinstance(query_id, str) or query_id in query_map:
            raise ValueError("invalid or duplicate query ID")
        if not isinstance(entity, str) or entity not in entity_category:
            raise ValueError("query references unknown entity")
        category = entity_category[entity]
        expected = category_value.get(category)
        if expected is None:
            raise ValueError("entity path has no terminal property")
        # Stored answer and proof are checked as independent consistency fields.
        if answer.get("query_id") != query_id or answer.get("entity") != entity or answer.get("answer") != expected:
            raise ValueError("gold answer disagrees with independently composed path")
        proof = answer.get("proof_fact_ids")
        expected_proof = [fact_by_relation_subject.get(("instance_of", entity)), fact_by_relation_subject.get(("has_property", category))]
        if not isinstance(proof, list) or proof != expected_proof or any(fid not in fact_ids for fid in proof):
            raise ValueError("proof references do not identify the ordered two-edge path")
        query_map[query_id] = {"entity": entity, "gold": expected}
    if not entity_category or not category_value:
        raise ValueError("empty world graph")
    return entity_category, category_value, query_map


def h2_sample(seed: int, partition: str, count: int) -> set[int]:
    key = f"legacy-ar:controlled-property-inheritance:v1:h2-world-sample:{seed}:{partition}:16"
    sample_seed = int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest()[:16], "little")
    return set(sorted(np.random.Generator(np.random.PCG64(sample_seed)).permutation(count)[:5].tolist()))


def expected_cells(route: str, world: dict, h2_selected: set[tuple[int, str, int]]) -> list[str]:
    entity_count = world.get("scale", {}).get("entities")
    if route in {"A", "B", "F", "O"}:
        return ["all"]
    if route in {"E", "G"}:
        return [str(q) for q in ({16: (1, 4, 16), 64: (1, 16, 64)}.get(entity_count, ()))]
    if route in {"C", "D"}:
        if entity_count != 16 or (world.get("seed"), world.get("partition"), world.get("world_index")) not in h2_selected:
            return []
        return ["1", "4", "16"]
    raise ValueError(f"unregistered route: {route}")


def build_expected_keys(
    worlds: list[dict], routes: list[str], expected_h2_groups: set[tuple[int, str]], errors: Counter
) -> set[tuple[str, str, str, str]]:
    accepted = {"A", "B", "C", "D", "E", "F", "G", "O"}
    if not routes or len(set(routes)) != len(routes) or any(route not in accepted for route in routes):
        errors["invalid_expected_route_list"] += 1
        return set()
    h2_selected: set[tuple[int, str, int]] = set()
    if any(route in {"C", "D"} for route in routes):
        small_by_group: dict[tuple[int, str], list[dict]] = defaultdict(list)
        for world in worlds:
            if world.get("scale", {}).get("entities") == 16:
                small_by_group[(world.get("seed"), world.get("partition"))].append(world)
        for (seed, partition), rows in small_by_group.items():
            rows.sort(key=lambda row: row.get("world_index", -1))
            if partition not in {"development", "confirmation"}:
                errors["invalid_h2_partition"] += 1
                continue
            if [row.get("world_index") for row in rows] != list(range(len(rows))):
                errors["h2_world_index_sequence_invalid"] += 1
                continue
            count = 100 if partition == "development" else 250
            if len(rows) != count:
                errors[f"h2_small_world_count_invalid:{seed}:{partition}"] += 1
                continue
            h2_selected.update((seed, partition, index) for index in h2_sample(seed, partition, len(rows)))
        if not expected_h2_groups:
            errors["missing_expected_h2_groups"] += 1
        if set(small_by_group) != expected_h2_groups:
            errors["h2_scale_group_inventory_mismatch"] += 1
    expected: set[tuple[str, str, str, str]] = set()
    for world in worlds:
        world_id = world.get("world_id")
        inputs = world.get("inputs", {})
        questions = inputs.get("questions", [])
        order = inputs.get("query_order", [q.get("query_id") for q in questions if isinstance(q, dict)])
        available = {q.get("query_id") for q in questions if isinstance(q, dict)}
        if not isinstance(order, list) or set(order) != available or len(order) != len(available):
            errors["query_order_inventory_mismatch"] += 1
            continue
        for route in routes:
            for cell in expected_cells(route, world, h2_selected):
                selected = order if cell == "all" else order[:int(cell)]
                expected.update((world_id, route, cell, query_id) for query_id in selected)
    return expected


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", required=True, type=Path, help="JSONL input worlds with annotations")
    parser.add_argument("--predictions", required=True, type=Path, help="JSONL rows: world_id, query_id, route, cell, answer")
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--expected-routes", required=True, help="Comma-separated registered route IDs expected in this file")
    parser.add_argument("--expected-h2-groups", default="", help="For C/D, exact comma-separated seed:partition input groups, e.g. 11:development")
    args = parser.parse_args()

    worlds = read_jsonl(args.worlds)
    predictions = read_jsonl(args.predictions)
    expected_routes = [value.strip() for value in args.expected_routes.split(",") if value.strip()]
    expected_h2_groups: set[tuple[int, str]] = set()
    try:
        for item in filter(None, (value.strip() for value in args.expected_h2_groups.split(","))):
            seed_text, partition = item.split(":", 1)
            group = (int(seed_text), partition)
            if group in expected_h2_groups or group[0] not in {11, 22, 33, 44, 55} or partition not in {"development", "confirmation"}:
                raise ValueError
            expected_h2_groups.add(group)
    except ValueError:
        expected_h2_groups.clear()
        errors = Counter({"invalid_expected_h2_groups": 1})
    else:
        errors = Counter()
    by_world: dict[str, tuple[dict, dict]] = {}
    input_partitions = {world.get("partition") for world in worlds}
    if len(input_partitions) != 1 or next(iter(input_partitions), None) not in {"development", "confirmation"}:
        errors["evaluation_worlds_must_have_one_registered_partition"] += 1
    input_partition = next(iter(input_partitions), None) if len(input_partitions) == 1 else None
    query_index: dict[tuple[str, str], str] = {}
    for world in worlds:
        world_id = world.get("world_id")
        if not isinstance(world_id, str) or world_id in by_world:
            errors["invalid_or_duplicate_world_id"] += 1
            continue
        try:
            _, _, queries = derive_world(world)
        except (TypeError, ValueError, KeyError) as exc:
            errors[f"world_invalid:{type(exc).__name__}:{exc}"] += 1
            continue
        by_world[world_id] = (world, queries)
        for query_id, details in queries.items():
            query_index[(world_id, query_id)] = details["gold"]

    expected_keys = build_expected_keys(worlds, expected_routes, expected_h2_groups, errors)
    seen: set[tuple[str, str, str, str]] = set()
    route_counts: Counter[str] = Counter()
    route_correct: Counter[str] = Counter()
    cell_counts: Counter[tuple[str, str]] = Counter()
    cell_correct: Counter[tuple[str, str]] = Counter()
    strata: dict[tuple[str, str, str, str, str], list[bool]] = defaultdict(list)
    direct_output_rows: dict[tuple[str, str], list[dict]] = defaultdict(list)
    direct_parse_failures = direct_parse_successes = 0
    for row in predictions:
        world_id, query_id, route, answer = (row.get(k) for k in ("world_id", "query_id", "route", "answer"))
        cell = str(row.get("cell", "all"))
        if not isinstance(world_id, str) or not isinstance(query_id, str) or not isinstance(route, str):
            errors["malformed_prediction_identity"] += 1
            continue
        key = (world_id, route, cell, query_id)
        if (world_id, query_id) not in query_index:
            errors["unknown_prediction_query"] += 1
            continue
        if key not in expected_keys:
            errors["prediction_outside_registered_route_scope"] += 1
            continue
        if key in seen:
            errors["duplicate_prediction"] += 1
            continue
        seen.add(key)
        if not isinstance(route, str) or not isinstance(answer, str):
            errors["malformed_prediction"] += 1
            continue
        if route == "D":
            raw_output = row.get("raw_teacher_output")
            if not isinstance(raw_output, str):
                errors["direct_teacher_raw_output_missing"] += 1
            else:
                direct_output_rows[(world_id, cell)].append({"query_id": query_id, "answer": answer, "raw": raw_output})
        gold = query_index[(world_id, query_id)]
        ok = answer == gold
        route_counts[route] += 1
        route_correct[route] += int(ok)
        cell_counts[(route, cell)] += 1
        cell_correct[(route, cell)] += int(ok)
        world, _ = by_world[world_id]
        scale = str(world.get("scale", {}).get("entities", "unknown"))
        strata[(route, cell, str(world.get("seed", "unknown")), str(world.get("partition", "unknown")), scale)].append(ok)

    missing = expected_keys - seen
    if missing:
        errors["missing_prediction"] += len(missing)
    direct_output_failures = 0
    for (world_id, cell), rows in direct_output_rows.items():
        world = by_world.get(world_id, ({}, {}))[0]
        try:
            q_count = int(cell)
            order = world["inputs"]["query_order"][:q_count]
            value_count = int(world["scale"]["values"])
        except (KeyError, TypeError, ValueError):
            errors["direct_teacher_cell_invalid"] += 1
            direct_output_failures += 1
            continue
        raw_values = {item["raw"] for item in rows}
        if len(raw_values) != 1 or len(rows) != q_count or [item["query_id"] for item in sorted(rows, key=lambda item: order.index(item["query_id"]) if item["query_id"] in order else q_count)] != order:
            errors["direct_teacher_output_group_mismatch"] += 1
            direct_output_failures += 1
            continue
        lines = next(iter(raw_values)).splitlines()
        parsed = len(lines) == q_count and all(
            re.fullmatch(r"value_(\d{2})", line) is not None and int(line[-2:]) < value_count
            for line in lines
        )
        if parsed:
            direct_parse_successes += 1
        else:
            direct_parse_failures += 1
        answers_by_query = {item["query_id"]: item["answer"] for item in rows}
        if parsed:
            if any(answers_by_query.get(query_id) != line for query_id, line in zip(order, lines, strict=True)):
                errors["direct_teacher_answer_not_replayed_from_raw"] += 1
                direct_output_failures += 1
        elif any(answers_by_query.get(query_id) != "" for query_id in order):
            errors["direct_teacher_parse_failure_not_encoded_as_empty"] += 1
            direct_output_failures += 1
    n = len(seen)
    correct = sum(route_correct.values())
    report = {
        "status": "PASS" if not errors and n == len(expected_keys) else "FAIL",
        "scope": "independent replay of predictions and strict raw Direct-D output alignment; does not validate model generation quality",
        "partition": input_partition,
        "expected_routes": expected_routes,
        "expected_h2_groups": sorted(f"{seed}:{partition}" for seed, partition in expected_h2_groups),
        "worlds_path_sha256": sha256(args.worlds),
        "predictions_path_sha256": sha256(args.predictions),
        "world_count": len(by_world),
        "expected_prediction_rows": len(expected_keys),
        "prediction_count": n,
        "direct_teacher_output_group_count": len(direct_output_rows),
        "direct_teacher_parse_success_groups": direct_parse_successes,
        "direct_teacher_parse_failure_groups": direct_parse_failures,
        "direct_teacher_output_group_failures": direct_output_failures,
        "correct_count": correct,
        "pooled_accuracy_descriptive_only": correct / n if n else None,
        "routes": {route: {"count": route_counts[route], "correct": route_correct[route], "accuracy": route_correct[route] / route_counts[route]} for route in sorted(route_counts)},
        "route_cells": {"|".join(key): {"count": cell_counts[key], "correct": cell_correct[key], "accuracy": cell_correct[key] / cell_counts[key]} for key in sorted(cell_counts)},
        "strata": {"|".join(key): {"count": len(values), "correct": sum(values), "accuracy": sum(values) / len(values)} for key, values in sorted(strata.items())},
        "errors": dict(sorted(errors.items())),
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "predictions": n, "errors": report["errors"]}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
