#!/usr/bin/env python3
"""Independent R104 fit generator audit and one-step relational oracle.

This code deliberately does not import the generator or its closure helper.
It reads the fit-only JSONL when explicitly invoked; no data is generated here.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
MANIFEST_PATH = ROOT / "experiments/r104_role_aware_pooling/template_manifest_v3.json"
RELATIONS = ("contains", "precedes", "assigned_to", "derived_from")
SCHEMA_LIST = tuple(itertools.permutations(RELATIONS, 3))
FIT_SIZE = 12_000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def independently_derive(edges: list[tuple[str, str, str]], rule: tuple[str, str, str]) -> set[tuple[str, str, str]]:
    """Literal nested-loop join, independent of generator's indexed adjacency."""
    left_relation, right_relation, head_relation = rule
    result: set[tuple[str, str, str]] = set()
    for relation_left, source, middle_left in edges:
        if relation_left != left_relation:
            continue
        for relation_right, middle_right, target in edges:
            if relation_right == right_relation and middle_left == middle_right:
                result.add((head_relation, source, target))
    return result


def expected_entities(split: str, seed: int, cluster_index: int) -> list[str]:
    values = []
    for slot in range(16):
        payload = f"LRAR-R104-v1|{split}|{seed}|{cluster_index}|entity|{slot}".encode()
        values.append("r104_" + hashlib.sha256(payload).hexdigest()[:12])
    return values


def expected_fact_specs(schema: tuple[str, str, str], reverse: bool, entities: list[str]) -> set[tuple[str, str, str, str]]:
    body1, body2, _ = schema
    if reverse:
        a, middle, c = entities[2], entities[1], entities[0]
        d, alt_middle, f = entities[5], entities[4], entities[3]
    else:
        a, middle, c = entities[0], entities[1], entities[2]
        d, alt_middle, f = entities[3], entities[4], entities[5]
    specs = {
        (body1, a, middle, "primary_first"),
        (body2, middle, c, "primary_second"),
        (body1, d, alt_middle, "alternate_first"),
        (body2, alt_middle, f, "alternate_second"),
    }
    for relation_index, relation in enumerate(RELATIONS):
        forward = ((relation_index % 2 == 0) != reverse)
        left, right = entities[6 + 2 * relation_index:8 + 2 * relation_index]
        source, target = (left, right) if forward else (right, left)
        specs.add((relation, source, target, "background"))
    return specs


def verify_cluster(row: dict, manifest: dict) -> list[str]:
    errors: list[str] = []
    index = row.get("cluster_index")
    if not isinstance(index, int) or not 0 <= index < FIT_SIZE:
        return ["cluster_index_out_of_range"]
    contract = manifest["generation_contract"]
    seed = int(contract["split_seeds"]["fit"])
    expected_schema_index = index % len(SCHEMA_LIST)
    expected_schema = SCHEMA_LIST[expected_schema_index]
    orientation_index = (index // len(SCHEMA_LIST)) % 2
    reverse = bool(orientation_index)
    repetition = index // (2 * len(SCHEMA_LIST))
    entities = expected_entities("fit", seed, index)

    if row.get("split") != "fit" or row.get("seed") != seed:
        errors.append("split_or_seed_mismatch")
    if row.get("cluster_id") != f"fit-{seed}-{index}":
        errors.append("cluster_id_mismatch")
    if row.get("schema_index") != expected_schema_index or tuple(row.get("schema", ())) != expected_schema:
        errors.append("schema_assignment_mismatch")
    if row.get("orientation") != ("reverse" if reverse else "forward"):
        errors.append("orientation_assignment_mismatch")
    if row.get("entities") != entities or len(set(row.get("entities", []))) != 16:
        errors.append("entity_ids_mismatch")

    rule = row.get("rule", {})
    body1, body2, head = expected_schema
    if (rule.get("body1"), rule.get("body2"), rule.get("head")) != expected_schema:
        errors.append("rule_schema_mismatch")
    lineage_start = contract["template_lineages"]["fit"][0]
    lineage_count = len(contract["template_lineages"]["fit"])
    schema_offset = (repetition + expected_schema_index + orientation_index) % lineage_count
    expected_rule_template = lineage_start + schema_offset
    if rule.get("template_id") != expected_rule_template:
        errors.append("rule_template_assignment_mismatch")
    elif rule.get("text") != manifest["rule_templates"][expected_rule_template].format(p1=body1, p2=body2, p3=head):
        errors.append("rule_render_mismatch")

    facts = row.get("facts", [])
    if len(facts) != 8:
        errors.append("fact_count_not_eight")
    expected_specs = expected_fact_specs(expected_schema, reverse, entities)
    actual_specs = {
        (fact.get("relation"), fact.get("source"), fact.get("target"), fact.get("role"))
        for fact in facts
    }
    if actual_specs != expected_specs:
        errors.append("fact_graph_or_role_mismatch")
    if len({fact.get("fact_id") for fact in facts}) != len(facts):
        errors.append("duplicate_fact_ids")

    occurrence_by_relation: Counter[str] = Counter()
    for fact in facts:
        relation = fact.get("relation")
        if relation not in RELATIONS:
            errors.append("unknown_fact_relation")
            continue
        source, target = fact.get("source", ""), fact.get("target", "")
        text = fact.get("text", "")
        if source not in entities or target not in entities:
            errors.append("fact_endpoint_outside_entity_set")
        if text.count(source) != 1 or text.count(target) != 1 or source == target:
            errors.append("fact_entity_render_count_mismatch")
        else:
            if (text.find(source) < text.find(target)) != fact.get("source_first"):
                errors.append("source_first_label_mismatch")
        occurrence = fact.get("template_occurrence_index")
        if not isinstance(occurrence, int) or occurrence < 0:
            errors.append("invalid_template_occurrence_index")
            continue
        expected_template_id = lineage_start + ((repetition + RELATIONS.index(relation) + occurrence) % lineage_count)
        if fact.get("template_id") != expected_template_id:
            errors.append("fact_template_assignment_mismatch")
        template_list = manifest["fact_templates"][relation]
        if not lineage_start <= expected_template_id < lineage_start + lineage_count:
            errors.append("fact_template_outside_fit_lineage")
        elif text != template_list[expected_template_id].format(a=source, b=target):
            errors.append("fact_render_mismatch")
        occurrence_by_relation[relation] += 1
    for relation in RELATIONS:
        indices = sorted(f.get("template_occurrence_index") for f in facts if f.get("relation") == relation)
        if indices != list(range(occurrence_by_relation[relation])):
            errors.append("fact_occurrence_indices_not_permutation")

    edge_list = [(f["relation"], f["source"], f["target"]) for f in facts]
    derived = independently_derive(edge_list, expected_schema)
    if (head, entities[2] if reverse else entities[0], entities[0] if reverse else entities[2]) not in derived:
        errors.append("positive_witness_not_derived")
    expected_true_source = entities[2] if reverse else entities[0]
    expected_true_target = entities[0] if reverse else entities[2]
    expected_unknown_target = entities[15]
    if (head, expected_true_source, expected_unknown_target) in derived:
        errors.append("unknown_witness_is_derived")

    base_template = lineage_start + ((repetition + 3 * expected_schema_index + orientation_index) % lineage_count)
    seen_answers = set()
    queries = row.get("queries", [])
    if len(queries) != 2:
        errors.append("query_count_not_two")
    for query in queries:
        answer = query.get("answer")
        if answer in seen_answers:
            errors.append("duplicate_query_answer_class")
        seen_answers.add(answer)
        if answer == "TRUE":
            expected = (head, expected_true_source, expected_true_target)
            expected_template = base_template
            proof_depth = 1
        elif answer == "UNKNOWN":
            expected = (head, expected_true_source, expected_unknown_target)
            expected_template = lineage_start + ((base_template - lineage_start + 1) % lineage_count)
            proof_depth = 0
        else:
            errors.append("invalid_query_answer_class")
            continue
        if (query.get("predicate"), query.get("source"), query.get("target")) != expected:
            errors.append("query_arguments_mismatch")
        if query.get("source") not in entities or query.get("target") not in entities:
            errors.append("query_endpoint_outside_entity_set")
        if not isinstance(query.get("query_id"), str) or not query.get("query_id"):
            errors.append("invalid_query_id")
        if query.get("proof_depth") != proof_depth:
            errors.append("query_proof_depth_mismatch")
        if query.get("template_id") != expected_template:
            errors.append("query_template_assignment_mismatch")
        elif query.get("text") != manifest["query_templates"][expected_template].format(p=head, a=expected[1], b=expected[2]):
            errors.append("query_render_mismatch")
        derived_truth = (query.get("predicate"), query.get("source"), query.get("target")) in derived
        if derived_truth != (answer == "TRUE"):
            errors.append("independent_oracle_answer_mismatch")
    if seen_answers != {"TRUE", "UNKNOWN"}:
        errors.append("paired_answer_classes_missing")
    return errors


def verify_fit_file(path: Path, manifest: dict) -> dict:
    cell_counts: Counter[tuple[int, str]] = Counter()
    fact_template_counts: Counter[tuple[str, int]] = Counter()
    rule_template_counts: Counter[int] = Counter()
    query_template_counts: Counter[int] = Counter()
    all_entities: set[str] = set()
    seen_clusters: set[str] = set()
    seen_entities: set[str] = set()
    seen_fact_ids: set[str] = set()
    seen_query_ids: set[str] = set()
    errors: Counter[str] = Counter()
    rows = 0
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            try:
                row = json.loads(line)
            except Exception:
                errors["invalid_json"] += 1
                continue
            rows += 1
            for issue in verify_cluster(row, manifest):
                errors[issue] += 1
            cell_counts[(row.get("schema_index", -1), row.get("orientation", "?"))] += 1
            cluster_id = row.get("cluster_id")
            if cluster_id in seen_clusters:
                errors["duplicate_cluster_id"] += 1
            seen_clusters.add(cluster_id)
            row_entities = row.get("entities", [])
            if any(entity in all_entities for entity in row_entities):
                errors["entity_id_cross_cluster_overlap"] += 1
            all_entities.update(row_entities)
            for fact in row.get("facts", []):
                fact_id = fact.get("fact_id")
                if not isinstance(fact_id, str) or not fact_id:
                    errors["invalid_fact_id"] += 1
                elif fact_id in seen_fact_ids:
                    errors["duplicate_fact_id_global"] += 1
                seen_fact_ids.add(fact_id)
                fact_template_counts[(fact.get("relation", "?"), fact.get("template_id", -1))] += 1
            rule_template_counts[row.get("rule", {}).get("template_id", -1)] += 1
            for query in row.get("queries", []):
                query_id = query.get("query_id")
                if not isinstance(query_id, str) or not query_id:
                    errors["invalid_query_id_global"] += 1
                elif query_id in seen_query_ids:
                    errors["duplicate_query_id_global"] += 1
                seen_query_ids.add(query_id)
                query_template_counts[query.get("template_id", -1)] += 1
    expected_cells = {(i, orientation) for i in range(24) for orientation in ("forward", "reverse")}
    if rows != FIT_SIZE:
        errors["fit_row_count_mismatch"] += 1
    if set(cell_counts) != expected_cells or any(count != 250 for count in cell_counts.values()):
        errors["schema_orientation_cell_count_mismatch"] += 1
    if len(seen_clusters) != rows:
        errors["cluster_id_cardinality_mismatch"] += 1
    expected_templates = set(range(8))
    if set(rule_template_counts) != expected_templates or set(query_template_counts) != expected_templates:
        errors["rule_or_query_template_coverage_mismatch"] += 1
    for relation in RELATIONS:
        ids = {template_id for rel, template_id in fact_template_counts if rel == relation}
        if ids != expected_templates:
            errors[f"fact_template_coverage_{relation}"] += 1
    return {
        "status": "PASS_FIT_FILE_AUDIT" if not errors else "FAIL_FIT_FILE_AUDIT",
        "rows": rows,
        "schema_orientation_cells": len(cell_counts),
        "cell_counts": {f"{s}:{o}": n for (s, o), n in sorted(cell_counts.items())},
        "unique_clusters": len(seen_clusters),
        "unique_entity_ids": len(all_entities),
        "unique_fact_ids": len(seen_fact_ids),
        "unique_query_ids": len(seen_query_ids),
        "cross_cluster_entity_reuse": False if not errors.get("entity_id_cross_cluster_overlap") else True,
        "errors": dict(errors),
        "fit_sha256": sha256_file(path),
        "manifest_sha256": sha256_file(MANIFEST_PATH),
        "verifier_sha256": sha256_file(Path(__file__)),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit", type=Path, required=True)
    args = parser.parse_args()
    path = args.fit if args.fit.is_absolute() else ROOT / args.fit
    manifest = json.loads(MANIFEST_PATH.read_text())
    report = verify_fit_file(path, manifest)
    print(json.dumps(report, indent=2, sort_keys=True))
    if report["status"] != "PASS_FIT_FILE_AUDIT":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
