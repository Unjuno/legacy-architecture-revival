#!/usr/bin/env python3
"""Independent replay of raw factwise or whole-graph extraction outputs."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

SYMBOLS = {
    "entity": re.compile(r"^entity_(\d{2})$"),
    "category": re.compile(r"^category_(\d{2})$"),
    "value": re.compile(r"^value_(\d{2})$"),
}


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


def parse_edge(text: str, dims: tuple[int, int, int]) -> tuple[str, str, str] | None:
    parts = text.split("|")
    if len(parts) != 3:
        return None
    relation, subject, object_ = parts
    ent_n, cat_n, val_n = dims
    if relation == "instance_of":
        left, right = SYMBOLS["entity"].fullmatch(subject), SYMBOLS["category"].fullmatch(object_)
        if left is None or right is None or int(left.group(1)) >= ent_n or int(right.group(1)) >= cat_n:
            return None
    elif relation == "has_property":
        left, right = SYMBOLS["category"].fullmatch(subject), SYMBOLS["value"].fullmatch(object_)
        if left is None or right is None or int(left.group(1)) >= cat_n or int(right.group(1)) >= val_n:
            return None
    else:
        return None
    return relation, subject, object_


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", required=True, type=Path)
    parser.add_argument("--extractions", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    worlds = read_jsonl(args.worlds)
    predictions = read_jsonl(args.extractions)

    facts_by_world: dict[str, list[tuple[str, str, str]]] = {}
    dims_by_world: dict[str, tuple[int, int, int]] = {}
    errors: Counter[str] = Counter()
    for world in worlds:
        world_id = world.get("world_id")
        if not isinstance(world_id, str) or world_id in facts_by_world:
            errors["invalid_or_duplicate_world_id"] += 1
            continue
        try:
            dims = tuple(int(world["scale"][key]) for key in ("entities", "categories", "values"))
            facts = world["annotations"]["facts"]
            story = world["inputs"]["story"]
        except (KeyError, TypeError, ValueError):
            errors["world_schema_invalid"] += 1
            continue
        if not isinstance(facts, list) or not isinstance(story, list) or len(facts) != len(story):
            errors["world_fact_alignment_invalid"] += 1
            continue
        edge_list = []
        for index, fact in enumerate(facts):
            if not isinstance(fact, dict) or fact.get("input_index") != index:
                errors["world_fact_index_invalid"] += 1
                continue
            edge = (fact.get("relation"), fact.get("subject"), fact.get("object"))
            if not all(isinstance(value, str) for value in edge):
                errors["world_fact_edge_invalid"] += 1
                continue
            edge_list.append(edge)
        facts_by_world[world_id] = edge_list
        dims_by_world[world_id] = dims

    modes: dict[str, str] = {}
    predicted: dict[str, Counter] = defaultdict(Counter)
    parse_errors_by_world: dict[str, Counter] = defaultdict(Counter)
    parsed_count: Counter[str] = Counter()
    parse_error_count: Counter[str] = Counter()
    seen_fact_items: dict[str, set[tuple[str, int]]] = defaultdict(set)
    seen_graph_worlds: dict[str, set[str]] = defaultdict(set)

    def consume(route: str, world_id: str, raw: str) -> None:
        lines = raw.splitlines()
        if raw == "":
            lines = [""]
        for line in lines:
            edge = parse_edge(line, dims_by_world[world_id])
            if edge is None:
                parse_error_count[route] += 1
                parse_errors_by_world[route][world_id] += 1
            else:
                predicted[route][(world_id, *edge)] += 1
                parsed_count[route] += 1

    for row in predictions:
        world_id, route, mode, raw = (row.get(key) for key in ("world_id", "route", "mode", "raw_output"))
        if not isinstance(world_id, str) or world_id not in facts_by_world:
            errors["unknown_extraction_world"] += 1
            continue
        if not isinstance(route, str) or mode not in {"factwise", "graph"} or not isinstance(raw, str):
            errors["malformed_extraction_record"] += 1
            continue
        if route in modes and modes[route] != mode:
            errors["mixed_output_modes_within_route"] += 1
            continue
        modes[route] = mode
        if mode == "factwise":
            index = row.get("item_index")
            if not isinstance(index, int) or index < 0 or index >= len(facts_by_world[world_id]):
                errors["factwise_item_index_out_of_range"] += 1
                continue
            key = (world_id, index)
            if key in seen_fact_items[route]:
                errors["duplicate_factwise_item"] += 1
                continue
            seen_fact_items[route].add(key)
            consume(route, world_id, raw)
        else:
            if row.get("item_index") != 0 or world_id in seen_graph_worlds[route]:
                errors["duplicate_or_invalid_graph_record"] += 1
                continue
            seen_graph_worlds[route].add(world_id)
            consume(route, world_id, raw)

    for route, mode in modes.items():
        if mode == "factwise":
            for world_id, edges in facts_by_world.items():
                expected_keys = {(world_id, index) for index in range(len(edges))}
                missing = expected_keys - seen_fact_items[route]
                if missing:
                    errors[f"missing_factwise_items:{route}"] += len(missing)
        else:
            missing = set(facts_by_world) - seen_graph_worlds[route]
            if missing:
                errors[f"missing_graph_records:{route}"] += len(missing)

    reports = {}
    for route, mode in sorted(modes.items()):
        gold_edges = Counter((world_id, *edge) for world_id, edges in facts_by_world.items() for edge in edges)
        pred_edges = predicted[route]
        true_positive = sum((gold_edges & pred_edges).values())
        false_positive = sum(pred_edges.values()) - true_positive
        false_negative = sum(gold_edges.values()) - true_positive
        precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
        recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        exact_worlds = 0
        for world_id, edges in facts_by_world.items():
            gold = Counter(edges)
            pred = Counter({tuple(key[1:]): count for key, count in pred_edges.items() if key[0] == world_id})
            exact_worlds += int(gold == pred and not parse_errors_by_world[route][world_id])
        reports[route] = {
            "mode": mode,
            "gold_triples": sum(gold_edges.values()),
            "parsed_triples": parsed_count[route],
            "parse_errors": parse_error_count[route],
            "true_positive": true_positive,
            "false_positive": false_positive,
            "false_negative": false_negative,
            "micro_precision": precision,
            "micro_recall": recall,
            "micro_f1": f1,
            "graph_exact_worlds": exact_worlds,
            "graph_exact_world_fraction": exact_worlds / len(facts_by_world) if facts_by_world else None,
        }

    report = {
        "status": "PASS" if not errors else "FAIL",
        "scope": "independent parsing/replay of saved raw extraction strings; no model generation or serving cost validation",
        "worlds_sha256": sha256(args.worlds),
        "extractions_sha256": sha256(args.extractions),
        "world_count": len(facts_by_world),
        "routes": reports,
        "integrity_errors": dict(sorted(errors.items())),
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "world_count": report["world_count"], "routes": reports, "integrity_errors": report["integrity_errors"]}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
