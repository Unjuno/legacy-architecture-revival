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
        proof = answer.get("support_fact_ids")
        expected_proof = [fact_by_relation_subject.get(("instance_of", entity)), fact_by_relation_subject.get(("has_property", category))]
        if not isinstance(proof, list) or proof != expected_proof or any(fid not in fact_ids for fid in proof):
            raise ValueError("proof references do not identify the ordered two-edge path")
        query_map[query_id] = {"entity": entity, "gold": expected}
    if not entity_category or not category_value:
        raise ValueError("empty world graph")
    return entity_category, category_value, query_map


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", required=True, type=Path, help="JSONL input worlds with annotations")
    parser.add_argument("--predictions", required=True, type=Path, help="JSONL rows: world_id, query_id, route, answer")
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--expected-route", help="Require exactly this route identifier")
    args = parser.parse_args()

    worlds = read_jsonl(args.worlds)
    predictions = read_jsonl(args.predictions)
    by_world: dict[str, tuple[dict, dict]] = {}
    query_index: dict[tuple[str, str], str] = {}
    errors: Counter[str] = Counter()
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

    seen: set[tuple[str, str]] = set()
    correct = 0
    route_counts: Counter[str] = Counter()
    route_correct: Counter[str] = Counter()
    strata: dict[tuple[str, str, str], list[bool]] = defaultdict(list)
    for row in predictions:
        world_id, query_id, route, answer = (row.get(k) for k in ("world_id", "query_id", "route", "answer"))
        key = (world_id, query_id)
        if not isinstance(world_id, str) or not isinstance(query_id, str) or key not in query_index:
            errors["unknown_prediction_query"] += 1
            continue
        if key in seen:
            errors["duplicate_prediction"] += 1
            continue
        seen.add(key)
        if not isinstance(route, str) or not isinstance(answer, str):
            errors["malformed_prediction"] += 1
            continue
        if args.expected_route and route != args.expected_route:
            errors["route_mismatch"] += 1
        gold = query_index[key]
        ok = answer == gold
        correct += int(ok)
        route_counts[route] += 1
        route_correct[route] += int(ok)
        world, _ = by_world[world_id]
        scale = str(world.get("scale", {}).get("entities", "unknown"))
        strata[(route, str(world.get("partition", "unknown")), scale)].append(ok)

    missing = len(query_index) - len(seen)
    if missing:
        errors["missing_prediction"] += missing
    n = len(seen)
    report = {
        "status": "PASS" if not errors and n == len(query_index) else "FAIL",
        "scope": "independent replay of saved predictions; no model generation is validated",
        "worlds_path_sha256": sha256(args.worlds),
        "predictions_path_sha256": sha256(args.predictions),
        "world_count": len(by_world),
        "expected_query_count": len(query_index),
        "prediction_count": n,
        "correct_count": correct,
        "accuracy": correct / n if n else None,
        "routes": {route: {"count": route_counts[route], "correct": route_correct[route], "accuracy": route_correct[route] / route_counts[route]} for route in sorted(route_counts)},
        "strata": {"|".join(key): {"count": len(values), "correct": sum(values), "accuracy": sum(values) / len(values)} for key, values in sorted(strata.items())},
        "errors": dict(sorted(errors.items())),
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "queries": n, "accuracy": report["accuracy"], "errors": report["errors"]}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
