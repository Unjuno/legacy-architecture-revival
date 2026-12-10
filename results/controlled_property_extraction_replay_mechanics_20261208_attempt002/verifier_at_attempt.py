#!/usr/bin/env python3
"""Independent replay of saved extracted triples for controlled-property routes."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as source:
        for line_no, line in enumerate(source, 1):
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: expected object")
            rows.append(row)
    return rows


def edge_of(row: dict) -> tuple[str, str, str] | None:
    if row.get("status") == "parse_error":
        return None
    relation, subject, object_ = row.get("relation"), row.get("subject"), row.get("object")
    if all(isinstance(value, str) for value in (relation, subject, object_)):
        return relation, subject, object_
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", required=True, type=Path)
    parser.add_argument("--extractions", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    worlds = read_jsonl(args.worlds)
    predictions = read_jsonl(args.extractions)

    expected: dict[tuple[str, int], tuple[str, str, str]] = {}
    metadata: dict[str, tuple[str, str]] = {}
    errors: Counter[str] = Counter()
    for world in worlds:
        world_id = world.get("world_id")
        if not isinstance(world_id, str) or world_id in metadata:
            errors["invalid_or_duplicate_world_id"] += 1
            continue
        metadata[world_id] = (str(world.get("seed", "unknown")), str(world.get("partition", "unknown")))
        facts = world.get("annotations", {}).get("facts")
        story = world.get("inputs", {}).get("story")
        if not isinstance(facts, list) or not isinstance(story, list) or len(facts) != len(story):
            errors["world_fact_alignment_invalid"] += 1
            continue
        for index, fact in enumerate(facts):
            if not isinstance(fact, dict) or fact.get("input_index") != index:
                errors["world_fact_index_invalid"] += 1
                continue
            expected[(world_id, index)] = (fact.get("relation"), fact.get("subject"), fact.get("object"))

    predicted: dict[str, Counter] = defaultdict(Counter)
    parse_errors_by_world: dict[str, Counter] = defaultdict(Counter)
    seen: set[tuple[str, int]] = set()
    parse_errors: Counter[str] = Counter()
    for row in predictions:
        world_id, index, route = row.get("world_id"), row.get("input_index"), row.get("route")
        key = (world_id, index)
        if not isinstance(world_id, str) or not isinstance(index, int) or key not in expected:
            errors["unknown_extraction_input"] += 1
            continue
        if key in seen:
            errors["duplicate_extraction_input"] += 1
            continue
        seen.add(key)
        if not isinstance(route, str):
            errors["missing_route_id"] += 1
            continue
        if row.get("status") == "parse_error":
            digest = row.get("raw_output_sha256")
            if not isinstance(digest, str) or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest.lower()):
                errors["malformed_parse_error_record"] += 1
                continue
            parse_errors[route] += 1
            parse_errors_by_world[route][world_id] += 1
            continue
        edge = edge_of(row)
        if edge is None:
            errors["malformed_extraction_record"] += 1
            continue
        predicted[route][(world_id, *edge)] += 1

    if len(seen) != len(expected):
        errors["missing_extraction_input"] += len(expected) - len(seen)

    routes = sorted(set(predicted) | set(parse_errors))
    reports = {}
    for route in routes:
        gold_edges = Counter((world_id, *edge) for (world_id, _), edge in expected.items())
        pred_edges = predicted[route]
        true_positive = sum((gold_edges & pred_edges).values())
        false_positive = sum(pred_edges.values()) - true_positive
        false_negative = sum(gold_edges.values()) - true_positive
        precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
        recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        exact = 0
        for world_id in metadata:
            gold = Counter(edge for (wid, _), edge in expected.items() if wid == world_id)
            pred = Counter({edge: count for (wid, *edge), count in pred_edges.items() if wid == world_id})
            exact += int(gold == pred and not parse_errors_by_world[route][world_id])
        reports[route] = {
            "gold_triples": sum(gold_edges.values()),
            "predicted_triples": sum(pred_edges.values()),
            "parse_errors": parse_errors[route],
            "true_positive": true_positive,
            "false_positive": false_positive,
            "false_negative": false_negative,
            "micro_precision": precision,
            "micro_recall": recall,
            "micro_f1": f1,
            "graph_exact_worlds": exact,
            "graph_exact_world_fraction": exact / len(metadata) if metadata else None,
        }

    report = {
        "status": "PASS" if not errors else "FAIL",
        "scope": "independent replay of saved extraction records; no model generation or serving cost validation",
        "worlds_sha256": sha256(args.worlds),
        "extractions_sha256": sha256(args.extractions),
        "world_count": len(metadata),
        "expected_fact_inputs": len(expected),
        "extraction_rows": len(seen),
        "routes": reports,
        "integrity_errors": dict(sorted(errors.items())),
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "worlds": len(metadata), "fact_inputs": len(seen), "routes": reports, "integrity_errors": report["integrity_errors"]}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
