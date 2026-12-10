#!/usr/bin/env python3
"""Independent auditor for controlled property-inheritance worlds.

This file intentionally reimplements parsing, symbol decoding, composition
checks and proof closure. It does not import the generator.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "experiments/controlled_property_inheritance/study_spec_001.json").read_text())
MOD = SPEC["composition_holdout"]["modulus"]
TOKENS = {
    "entity": re.compile(r"^entity_(\d{2})$"),
    "category": re.compile(r"^category_(\d{2})$"),
    "value": re.compile(r"^value_(\d{2})$"),
}
FORM_RE = {
    "instance_of": [
        ("{ENTITY} belongs to class {CATEGORY}.", re.compile(r"^(entity_\d{2}) belongs to class (category_\d{2})\.$")),
        ("The class of {ENTITY} is {CATEGORY}.", re.compile(r"^The class of (entity_\d{2}) is (category_\d{2})\.$")),
        ("{ENTITY} is a member of class {CATEGORY}.", re.compile(r"^(entity_\d{2}) is a member of class (category_\d{2})\.$")),
        ("{ENTITY} falls under category {CATEGORY}.", re.compile(r"^(entity_\d{2}) falls under category (category_\d{2})\.$")),
    ],
    "has_property": [
        ("{CATEGORY} has trait {VALUE}.", re.compile(r"^(category_\d{2}) has trait (value_\d{2})\.$")),
        ("The trait of {CATEGORY} is {VALUE}.", re.compile(r"^The trait of (category_\d{2}) is (value_\d{2})\.$")),
        ("Members of {CATEGORY} are characterized by trait {VALUE}.", re.compile(r"^Members of (category_\d{2}) are characterized by trait (value_\d{2})\.$")),
        ("Trait {VALUE} is typical of category {CATEGORY}.", re.compile(r"^Trait (value_\d{2}) is typical of category (category_\d{2})\.$")),
    ],
}
QUERY_RE = re.compile(r"^Which trait does (entity_\d{2}) inherit\?$")
PARTITION_RESIDUES = {
    "train": set(SPEC["composition_holdout"]["train_allowed_residues"]),
    "development": {SPEC["composition_holdout"]["development_residue"]},
    "confirmation": {SPEC["composition_holdout"]["confirmation_residue"]},
}
SCALES = {(r["entities"], r["categories"], r["values"]) for r in SPEC["scales"]}


def _seed_for(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:16], "little")


def _symbol_mapping(seed: int, entity_count: int, kind: str, count: int) -> dict[int, int]:
    key = f"legacy-ar:controlled-property-inheritance:v1:symbols:{seed}:{entity_count}:{kind}"
    permutation = np.random.Generator(np.random.PCG64(_seed_for(key))).permutation(count).tolist()
    return {surface_idx: canonical_idx for canonical_idx, surface_idx in enumerate(permutation)}


def _parse_fact(text: str) -> tuple[str, str, str] | None:
    for relation, forms in FORM_RE.items():
        for form_index, (_, pattern) in enumerate(forms):
            match = pattern.fullmatch(text)
            if not match:
                continue
            left, right = match.groups()
            if relation == "instance_of":
                return relation, left, right
            if form_index == 3:
                return relation, right, left
            return relation, left, right
    return None


def audit_world(world: dict) -> list[str]:
    errors: list[str] = []
    partition, seed = world.get("partition"), world.get("seed")
    if partition not in PARTITION_RESIDUES:
        return ["unknown_partition"]
    if seed not in SPEC["partition_seeds"]:
        errors.append("unknown_seed")
    scale = world.get("scale", {})
    dimensions = (scale.get("entities"), scale.get("categories"), scale.get("values"))
    if dimensions not in SCALES:
        return errors + ["unknown_scale"]
    entity_count, category_count, value_count = dimensions
    inputs, annotations = world.get("inputs", {}), world.get("annotations", {})
    story, questions = inputs.get("story", []), inputs.get("questions", [])
    fact_annotations, answer_annotations = annotations.get("facts", []), annotations.get("answers", [])
    if not (len(story) == entity_count + category_count == len(fact_annotations)):
        errors.append("fact_count")
    entities = {f"entity_{i:02d}" for i in range(entity_count)}
    categories = {f"category_{i:02d}" for i in range(category_count)}
    values = {f"value_{i:02d}" for i in range(value_count)}
    fact_ids: set[str] = set()
    seen_inputs: set[int] = set()
    entity_map: dict[str, str] = {}
    category_map: dict[str, str] = {}
    edge_pairs: dict[str, set[tuple[int, int]]] = {"instance_of": set(), "has_property": set()}
    form_counts: dict[str, int] = {}
    ent_inverse = _symbol_mapping(seed, entity_count, "entity", entity_count)
    cat_inverse = _symbol_mapping(seed, entity_count, "category", category_count)
    val_inverse = _symbol_mapping(seed, entity_count, "value", value_count)
    allowed = PARTITION_RESIDUES[partition]

    if len(set(story)) != len(story):
        # Duplicate sentences can occur only if exact labels repeat, which the balanced
        # entity/category constraints prohibit for the entity relation; flag all.
        errors.append("duplicate_story_text")
    for ann in fact_annotations:
        fid = ann.get("fact_id")
        idx = ann.get("input_index")
        relation = ann.get("relation")
        subject, object_ = ann.get("subject"), ann.get("object")
        if not isinstance(fid, str) or fid in fact_ids:
            errors.append("duplicate_or_invalid_fact_id")
        fact_ids.add(fid)
        if not isinstance(idx, int) or idx < 0 or idx >= len(story) or idx in seen_inputs:
            errors.append("duplicate_or_invalid_input_index")
            continue
        seen_inputs.add(idx)
        parsed = _parse_fact(story[idx])
        if parsed is None or parsed != (relation, subject, object_):
            errors.append("surface_annotation_mismatch")
            continue
        form_id = ann.get("template_id")
        forms = FORM_RE.get(relation)
        if not isinstance(form_id, str) or forms is None:
            errors.append("unknown_template_id")
        else:
            expected_prefix = f"{relation}:{partition}:"
            if not form_id.startswith(expected_prefix):
                errors.append("wrong_partition_template")
            else:
                try:
                    form_index = int(form_id.rsplit(":", 1)[1])
                    if form_index >= len(forms):
                        raise ValueError
                    template_text = forms[form_index][0]
                    if partition == "train" and form_index >= 2:
                        errors.append("heldout_template_in_train")
                    if partition == "development" and form_index != 2:
                        errors.append("wrong_development_template")
                    if partition == "confirmation" and form_index != 3:
                        errors.append("wrong_confirmation_template")
                    # The independently parsed relation/arguments plus template ID bind
                    # the text to the correct typed slots; renderer constants are used
                    # for a second, literal equality check.
                    if relation == "instance_of":
                        expected = template_text.format(ENTITY=subject, CATEGORY=object_)
                    elif form_index == 3:
                        expected = template_text.format(VALUE=object_, CATEGORY=subject)
                    else:
                        expected = template_text.format(CATEGORY=subject, VALUE=object_)
                    if story[idx] != expected:
                        errors.append("template_render_mismatch")
                    form_counts[form_id] = form_counts.get(form_id, 0) + 1
                except (IndexError, ValueError):
                    errors.append("invalid_template_index")

        if relation == "instance_of":
            if subject not in entities or object_ not in categories or subject in entity_map:
                errors.append("invalid_or_duplicate_instance_edge")
            else:
                entity_map[subject] = object_
                ei = ent_inverse[int(subject[-2:])]
                ci = cat_inverse[int(object_[-2:])]
                edge_pairs[relation].add((ei, ci))
                if (ei + ci) % MOD not in allowed:
                    errors.append("entity_category_cell_leak")
        elif relation == "has_property":
            if subject not in categories or object_ not in values or subject in category_map:
                errors.append("invalid_or_duplicate_property_edge")
            else:
                category_map[subject] = object_
                ci = cat_inverse[int(subject[-2:])]
                vi = val_inverse[int(object_[-2:])]
                edge_pairs[relation].add((ci, vi))
                if (ci + vi) % MOD not in allowed:
                    errors.append("category_value_cell_leak")
        else:
            errors.append("unknown_relation")

    if seen_inputs != set(range(len(story))):
        errors.append("uncovered_story_input")
    if set(entity_map) != entities:
        errors.append("entity_coverage")
    if set(category_map) != categories:
        errors.append("category_coverage")
    if len(set(category_map.values())) != value_count or set(category_map.values()) != values:
        errors.append("category_value_not_bijective")
    entity_counts = {c: 0 for c in categories}
    for c in entity_map.values():
        if c in entity_counts:
            entity_counts[c] += 1
    if any(count != entity_count // category_count for count in entity_counts.values()):
        errors.append("entity_category_not_balanced")

    if len(questions) != entity_count or len(answer_annotations) != entity_count:
        errors.append("query_count")
    q_by_id: dict[str, dict] = {}
    for question in questions:
        qid, text = question.get("query_id"), question.get("text")
        match = QUERY_RE.fullmatch(text or "")
        if not match or match.group(1) not in entities or not isinstance(qid, str):
            errors.append("invalid_query_surface")
            continue
        if qid in q_by_id:
            errors.append("duplicate_query_id")
        q_by_id[qid] = question
        if qid != f"q_{match.group(1)}":
            errors.append("query_id_surface_mismatch")
    answer_by_id: dict[str, dict] = {}
    for ans in answer_annotations:
        qid = ans.get("query_id")
        if not isinstance(qid, str) or qid in answer_by_id:
            errors.append("duplicate_or_invalid_answer_id")
            continue
        answer_by_id[qid] = ans
        entity, answer = ans.get("entity"), ans.get("answer")
        if entity not in entities or answer not in values:
            errors.append("unknown_answer_symbol")
            continue
        expected_category = entity_map.get(entity)
        expected_value = category_map.get(expected_category)
        if answer != expected_value:
            errors.append("answer_not_two_edge_closure")
        instance_fact = next((f for f in fact_annotations if f.get("relation") == "instance_of" and f.get("subject") == entity), None)
        property_fact = next((f for f in fact_annotations if f.get("relation") == "has_property" and f.get("subject") == expected_category), None)
        expected_proof = [instance_fact.get("fact_id") if instance_fact else None, property_fact.get("fact_id") if property_fact else None]
        if ans.get("proof_fact_ids") != expected_proof:
            errors.append("proof_not_exact_ordered_path")
        question = q_by_id.get(qid)
        if question:
            q_match = QUERY_RE.fullmatch(question["text"])
            if q_match is None or q_match.group(1) != entity:
                errors.append("answer_query_entity_mismatch")
    if set(q_by_id) != set(answer_by_id):
        errors.append("query_answer_id_set_mismatch")
    order = inputs.get("query_order")
    if not isinstance(order, list) or len(order) != entity_count or len(set(order)) != len(order) or set(order) != set(q_by_id) or order != [q.get("query_id") for q in questions]:
        errors.append("query_order_not_permutation")
    if world.get("world_id") != f"s{seed}_{partition}_n{entity_count}_w{world.get('world_index', 0):06d}":
        errors.append("world_id_mismatch")
    return errors


def audit_files(paths: list[Path] | dict[str, Path], expected_inventory: list[dict] | None = None) -> dict:
    seen_world_ids: set[str] = set()
    seen_seed_partition_scale_index: set[tuple] = set()
    totals = {"files": 0, "worlds": 0, "facts": 0, "queries": 0, "errors": 0}
    by_partition: dict[str, int] = {}
    by_scale: dict[str, int] = {}
    error_counts: dict[str, int] = {}
    cells_by_partition: dict[str, set[tuple[str, str, int, int]]] = {}
    counts_by_seed_partition_scale: dict[tuple[int, str, int], int] = {}
    indices_by_seed_partition_scale: dict[tuple[int, str, int], set[int]] = {}
    file_hashes = []
    role_paths = paths if isinstance(paths, dict) else {f"input_{i}": p for i, p in enumerate(paths)}
    for role, path in sorted(role_paths.items()):
        raw = path.read_bytes()
        file_hashes.append({"role": role, "path": str(path), "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)})
        totals["files"] += 1
        for line_no, line in enumerate(raw.splitlines(), 1):
            try:
                world = json.loads(line)
            except Exception:
                errors = ["invalid_json"]
                world = None
            if world is None:
                for e in errors:
                    error_counts[e] = error_counts.get(e, 0) + 1
                totals["errors"] += len(errors)
                continue
            totals["worlds"] += 1
            part = world.get("partition")
            world_id = world.get("world_id")
            dimensions = world.get("scale", {})
            n = dimensions.get("entities")
            totals["facts"] += len(world.get("annotations", {}).get("facts", []))
            totals["queries"] += len(world.get("annotations", {}).get("answers", []))
            by_partition[part] = by_partition.get(part, 0) + 1
            by_scale[str(n)] = by_scale.get(str(n), 0) + 1
            key = (world.get("seed"), part, n, world.get("world_index", 0))
            local_errors = audit_world(world)
            if world_id in seen_world_ids:
                local_errors.append("duplicate_global_world_id")
            seen_world_ids.add(world_id)
            if key in seen_seed_partition_scale_index:
                local_errors.append("duplicate_global_world_key")
            seen_seed_partition_scale_index.add(key)
            group_key = (world.get("seed"), part, n)
            counts_by_seed_partition_scale[group_key] = counts_by_seed_partition_scale.get(group_key, 0) + 1
            indices_by_seed_partition_scale.setdefault(group_key, set()).add(world.get("world_index", 0))
            facts = world.get("annotations", {}).get("facts", [])
            ent_inv = _symbol_mapping(world.get("seed"), n, "entity", n) if n in (16, 64) else {}
            cat_inv = _symbol_mapping(world.get("seed"), n, "category", dimensions.get("categories", 0)) if n in (16, 64) else {}
            val_inv = _symbol_mapping(world.get("seed"), n, "value", dimensions.get("values", 0)) if n in (16, 64) else {}
            for fact in facts:
                rel, subj, obj = fact.get("relation"), fact.get("subject"), fact.get("object")
                if rel == "instance_of" and subj in {f"entity_{i:02d}" for i in range(n)} and obj in {f"category_{i:02d}" for i in range(dimensions.get("categories", 0))}:
                    cell = (str(world.get("seed")), "instance_of", ent_inv[int(subj[-2:])], cat_inv[int(obj[-2:])])
                    cells_by_partition.setdefault(part, set()).add(cell)
                elif rel == "has_property" and subj in {f"category_{i:02d}" for i in range(dimensions.get("categories", 0))} and obj in {f"value_{i:02d}" for i in range(dimensions.get("values", 0))}:
                    cell = (str(world.get("seed")), "has_property", cat_inv[int(subj[-2:])], val_inv[int(obj[-2:])])
                    cells_by_partition.setdefault(part, set()).add(cell)
            for e in local_errors:
                error_counts[e] = error_counts.get(e, 0) + 1
            totals["errors"] += len(local_errors)
    for seed_partition in {(seed, part) for seed, part, _ in counts_by_seed_partition_scale}:
        group_counts = [
            count for (seed, part, _), count in counts_by_seed_partition_scale.items()
            if (seed, part) == seed_partition
        ]
        if len(group_counts) != len(SPEC["scales"]) or len(set(group_counts)) != 1:
            error_counts["scale_count_imbalance"] = error_counts.get("scale_count_imbalance", 0) + 1
            totals["errors"] += 1
    for (seed, part, scale), count in counts_by_seed_partition_scale.items():
        if indices_by_seed_partition_scale[(seed, part, scale)] != set(range(count)):
            error_counts["noncontiguous_world_indices"] = error_counts.get("noncontiguous_world_indices", 0) + 1
            totals["errors"] += 1
    partitions = sorted(cells_by_partition)
    for i, p1 in enumerate(partitions):
        for p2 in partitions[i + 1 :]:
            overlap = cells_by_partition[p1] & cells_by_partition[p2]
            if overlap:
                error_counts["cross_partition_composition_overlap"] = error_counts.get("cross_partition_composition_overlap", 0) + len(overlap)
                totals["errors"] += len(overlap)
    world_inventory = [
        {"seed": seed, "partition": part, "entities": scale, "count": count}
        for (seed, part, scale), count in sorted(counts_by_seed_partition_scale.items())
    ]
    if expected_inventory is not None and world_inventory != expected_inventory:
        error_counts["expected_world_inventory_mismatch"] = error_counts.get("expected_world_inventory_mismatch", 0) + 1
        totals["errors"] += 1
    result = {
        "status": "PASS" if totals["errors"] == 0 else "FAIL",
        "totals": totals,
        "worlds_by_partition": dict(sorted(by_partition.items())),
        "worlds_by_entity_scale": dict(sorted(by_scale.items())),
        "error_counts": dict(sorted(error_counts.items())),
        "input_file_hashes": file_hashes,
        "world_inventory": world_inventory,
    }
    result["status"] = "PASS" if totals["errors"] == 0 else "FAIL"
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", nargs="+", type=Path)
    source.add_argument("--input-role", nargs="+", metavar="ROLE=PATH")
    parser.add_argument("--expected-inventory", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        parser.error(f"refusing to overwrite report: {args.report}")
    if args.input_role:
        role_paths = {}
        for item in args.input_role:
            role, sep, path = item.partition("=")
            if not sep or not role or role in role_paths:
                parser.error(f"invalid or duplicate --input-role: {item}")
            role_paths[role] = Path(path)
        inputs = role_paths
    else:
        inputs = args.input
    expected = json.loads(args.expected_inventory.read_text()) if args.expected_inventory else None
    report = audit_files(inputs, expected)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
