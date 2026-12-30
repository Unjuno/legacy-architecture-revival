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


def h2_sample(seed: int, partition: str, count: int) -> set[int]:
    import numpy as np

    key = f"legacy-ar:controlled-property-inheritance:v1:h2-world-sample:{seed}:{partition}:16"
    sample_seed = int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest()[:16], "little")
    return set(np.random.Generator(np.random.PCG64(sample_seed)).permutation(count)[:5].tolist())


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


def verify(worlds: list[dict], predictions: list[dict], expected_routes: list[str] | None = None,
           expected_h2_groups: list[str] | None = None) -> dict:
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
            facts, story = world["annotations"]["facts"], world["inputs"]["story"]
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
        facts_by_world[world_id], dims_by_world[world_id] = edge_list, dims

    group_strings = expected_h2_groups or []
    h2_groups: set[tuple[int, str]] = set()
    for item in group_strings:
        try:
            seed_text, partition = item.split(":", 1)
            group = (int(seed_text), partition)
            if group in h2_groups or group[0] not in {11, 22, 33, 44, 55} or partition not in {"development", "confirmation"}:
                raise ValueError
            h2_groups.add(group)
        except ValueError:
            errors["invalid_expected_h2_groups"] += 1
    observed_routes = sorted({row.get("route") for row in predictions if isinstance(row.get("route"), str)})
    route_list = expected_routes if expected_routes is not None else observed_routes
    extraction_routes = (sorted(set(route_list) & {"A", "B", "C", "F", "O"})
                         if expected_routes is not None else route_list)
    if expected_routes is not None and (len(route_list) != len(set(route_list)) or any(route not in {"A", "B", "C", "D", "E", "F", "G", "O"} for route in route_list)):
        errors["expected_route_list_invalid"] += 1
    if expected_routes is not None and observed_routes != extraction_routes:
        errors["extraction_route_inventory_mismatch"] += 1
    if "C" in extraction_routes and not h2_groups:
        errors["h2_groups_required_for_route_C"] += 1
    if "C" not in extraction_routes and h2_groups:
        errors["unexpected_h2_groups"] += 1

    worlds_by_group: dict[tuple[int, str], list[dict]] = defaultdict(list)
    for world in worlds:
        if world.get("scale", {}).get("entities") == 16 and type(world.get("seed")) is int:
            worlds_by_group[(world["seed"], world.get("partition"))].append(world)
    selected_c_worlds: set[str] = set()
    for seed, partition in h2_groups:
        rows = sorted(worlds_by_group.get((seed, partition), []), key=lambda row: row.get("world_index", -1))
        expected_count = 100 if partition == "development" else 250
        if len(rows) != expected_count or [row.get("world_index") for row in rows] != list(range(expected_count)):
            errors[f"h2_world_inventory_invalid:{seed}:{partition}"] += 1
            continue
        selected = h2_sample(seed, partition, expected_count)
        selected_c_worlds.update(row["world_id"] for row in rows if row.get("world_index") in selected)
    scope: dict[str, set[str]] = {}
    for route in extraction_routes:
        scope[route] = selected_c_worlds if route == "C" else set(facts_by_world)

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
        if not isinstance(route, str) or route not in scope or world_id not in scope[route]:
            errors["extraction_outside_expected_scope"] += 1
            continue
        if mode not in {"factwise", "graph"} or not isinstance(raw, str):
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

    if sorted(modes) != extraction_routes:
        errors["extraction_route_coverage_mismatch"] += 1
    for route, mode in modes.items():
        expected_worlds = scope[route]
        if mode == "factwise":
            for world_id in expected_worlds:
                missing = {(world_id, index) for index in range(len(facts_by_world[world_id]))} - seen_fact_items[route]
                if missing:
                    errors[f"missing_factwise_items:{route}"] += len(missing)
        else:
            missing = expected_worlds - seen_graph_worlds[route]
            if missing:
                errors[f"missing_graph_records:{route}"] += len(missing)

    reports = {}
    for route, mode in sorted(modes.items()):
        route_worlds = scope[route]
        gold_edges = Counter((world_id, *edge) for world_id in route_worlds for edge in facts_by_world[world_id])
        pred_edges = predicted[route]
        true_positive = sum((gold_edges & pred_edges).values())
        false_positive = sum(pred_edges.values()) - true_positive
        false_negative = sum(gold_edges.values()) - true_positive
        precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
        recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        exact_worlds = 0
        for world_id in route_worlds:
            gold = Counter(facts_by_world[world_id])
            pred = Counter({tuple(key[1:]): count for key, count in pred_edges.items() if key[0] == world_id})
            exact_worlds += int(gold == pred and not parse_errors_by_world[route][world_id])
        reports[route] = {
            "mode": mode, "scoped_world_count": len(route_worlds),
            "gold_triples": sum(gold_edges.values()), "parsed_triples": parsed_count[route],
            "parse_errors": parse_error_count[route], "true_positive": true_positive,
            "false_positive": false_positive, "false_negative": false_negative,
            "micro_precision": precision, "micro_recall": recall, "micro_f1": f1,
            "graph_exact_worlds": exact_worlds,
            "graph_exact_world_fraction": exact_worlds / len(route_worlds) if route_worlds else None,
        }
    return {"status": "PASS" if not errors else "FAIL",
            "scope": "independent parsing/replay of raw extraction strings within preregistered route/world scopes; no runtime validation",
            "worlds_sha256": None, "extractions_sha256": None, "world_count": len(facts_by_world),
            "expected_routes": route_list, "expected_h2_groups": sorted(f"{s}:{p}" for s, p in h2_groups),
            "routes": reports, "integrity_errors": dict(sorted(errors.items()))}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", required=True, type=Path)
    parser.add_argument("--extractions", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--expected-routes", help="Comma-separated full prediction route inventory")
    parser.add_argument("--expected-h2-groups", default="", help="Exact seed:partition scope for route C")
    args = parser.parse_args()
    worlds = read_jsonl(args.worlds)
    predictions = read_jsonl(args.extractions)
    route_arg = [value.strip() for value in args.expected_routes.split(",") if value.strip()] if args.expected_routes else None
    groups = [value.strip() for value in args.expected_h2_groups.split(",") if value.strip()]
    report = verify(worlds, predictions, route_arg, groups)
    report["worlds_sha256"] = sha256(args.worlds)
    report["extractions_sha256"] = sha256(args.extractions)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "world_count": report["world_count"], "routes": report["routes"], "integrity_errors": report["integrity_errors"]}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
