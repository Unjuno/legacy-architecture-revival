#!/usr/bin/env python3
"""Deterministic project-authored property-inheritance worlds."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "experiments/controlled_property_inheritance/study_spec_001.json"
SPEC = json.loads(SPEC_PATH.read_text())
PARTITIONS = ("train", "development", "confirmation")
SCALE_ROWS = {row["entities"]: row for row in SPEC["scales"]}
RESIDUES = {
    "train": set(SPEC["composition_holdout"]["train_allowed_residues"]),
    "development": {SPEC["composition_holdout"]["development_residue"]},
    "confirmation": {SPEC["composition_holdout"]["confirmation_residue"]},
}
DOMAIN = "legacy-ar:controlled-property-inheritance:v1"


def _seed_for(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:16], "little")


def _rng_for_world(seed: int, partition: str, entities: int, world_index: int) -> np.random.Generator:
    key = f"{DOMAIN}:{seed}:{partition}:{entities}:{world_index}"
    return np.random.Generator(np.random.PCG64(_seed_for(key)))


def _rng_for_queries(seed: int, partition: str, entities: int, world_index: int) -> np.random.Generator:
    key = f"{DOMAIN}:query-order:{seed}:{partition}:{entities}:{world_index}"
    return np.random.Generator(np.random.PCG64(_seed_for(key)))


def _symbol_permutation(seed: int, entities: int, kind: str, count: int) -> list[int]:
    key = f"{DOMAIN}:symbols:{seed}:{entities}:{kind}"
    return np.random.Generator(np.random.PCG64(_seed_for(key))).permutation(count).tolist()


def _perfect_matching(left_count: int, right_count: int, allowed, rng: np.random.Generator) -> list[int]:
    """Assign each left node a distinct right node using randomized Kuhn matching."""
    if left_count != right_count:
        raise ValueError("perfect matching requires equal sides")
    right_to_left: dict[int, int] = {}
    randomized_edges = {}
    for left in range(left_count):
        candidates = [right for right in range(right_count) if allowed(left, right)]
        if not candidates:
            raise ValueError(f"no allowed matching edge for left node {left}")
        randomized_edges[left] = rng.permutation(candidates).tolist()

    def augment(left: int, seen: set[int]) -> bool:
        for right in randomized_edges[left]:
            if right in seen:
                continue
            seen.add(right)
            prior = right_to_left.get(right)
            if prior is None or augment(prior, seen):
                right_to_left[right] = left
                return True
        return False

    for left in rng.permutation(left_count).tolist():
        if not augment(left, set()):
            raise ValueError("allowed category/value cells do not admit a perfect matching")
    result = [-1] * left_count
    for right, left in right_to_left.items():
        result[left] = right
    if any(value < 0 for value in result):
        raise AssertionError("matching omitted a category")
    return result


def _balanced_entity_assignment(
    entity_count: int,
    category_count: int,
    allowed,
    rng: np.random.Generator,
) -> list[int]:
    """Give each entity one category and exactly E/C entities per category."""
    if entity_count % category_count:
        raise ValueError("entity/category ratio must be integral")
    capacity = entity_count // category_count
    slots = [(cat, slot) for cat in rng.permutation(category_count).tolist() for slot in range(capacity)]
    entity_edges: dict[int, list[int]] = {}
    for entity in range(entity_count):
        eligible = [idx for idx, (cat, _) in enumerate(slots) if allowed(entity, cat)]
        if not eligible:
            raise ValueError(f"entity {entity} has no allowed category slot")
        entity_edges[entity] = rng.permutation(eligible).tolist()
    slot_to_entity: dict[int, int] = {}

    def augment(entity: int, seen: set[int]) -> bool:
        for slot_idx in entity_edges[entity]:
            if slot_idx in seen:
                continue
            seen.add(slot_idx)
            prior = slot_to_entity.get(slot_idx)
            if prior is None or augment(prior, seen):
                slot_to_entity[slot_idx] = entity
                return True
        return False

    for entity in rng.permutation(entity_count).tolist():
        if not augment(entity, set()):
            raise ValueError("allowed entity/category cells do not admit balanced assignment")
    assignment = [-1] * entity_count
    for slot_idx, entity in slot_to_entity.items():
        assignment[entity] = slots[slot_idx][0]
    if any(cat < 0 for cat in assignment):
        raise AssertionError("entity matching omitted an entity")
    return assignment


def _render(template_id: str, template: str, **symbols: str) -> str:
    del template_id  # template identity is archived separately from input text.
    return template.format(**symbols)


def build_world(seed: int, partition: str, entity_count: int, world_index: int) -> dict:
    if partition not in RESIDUES:
        raise ValueError(f"unknown partition: {partition}")
    if entity_count not in SCALE_ROWS:
        raise ValueError(f"unknown entity scale: {entity_count}")
    scale = SCALE_ROWS[entity_count]
    category_count, value_count = scale["categories"], scale["values"]
    allowed_residues = RESIDUES[partition]
    rng = _rng_for_world(seed, partition, entity_count, world_index)

    entity_labels = _symbol_permutation(seed, entity_count, "entity", entity_count)
    category_labels = _symbol_permutation(seed, entity_count, "category", category_count)
    value_labels = _symbol_permutation(seed, entity_count, "value", value_count)

    entity_to_category = _balanced_entity_assignment(
        entity_count,
        category_count,
        lambda entity, category: (entity + category) % 4 in allowed_residues,
        rng,
    )
    category_to_value = _perfect_matching(
        category_count,
        value_count,
        lambda category, value: (category + value) % 4 in allowed_residues,
        rng,
    )

    def entity_token(i: int) -> str:
        return f"entity_{entity_labels[i]:02d}"

    def category_token(i: int) -> str:
        return f"category_{category_labels[i]:02d}"

    def value_token(i: int) -> str:
        return f"value_{value_labels[i]:02d}"

    template_defs = SPEC["surface_templates"]
    fact_buffer: list[tuple[str, str, str, str]] = []
    fact_input: list[str] = []
    facts_gold: list[dict] = []

    def add_fact(relation: str, subject: str, object_: str) -> None:
        forms = template_defs[relation][partition]
        local_index = int(rng.integers(0, len(forms)))
        global_offset = {"train": 0, "development": 2, "confirmation": 3}[partition]
        form_index = global_offset + local_index
        template_id = f"{relation}:{partition}:{form_index}"
        if relation == "instance_of":
            text = _render(template_id, forms[local_index], ENTITY=subject, CATEGORY=object_)
        else:
            text = _render(template_id, forms[local_index], CATEGORY=subject, VALUE=object_)
        fact_buffer.append((relation, subject, object_, template_id))
        fact_input.append(text)

    entity_fact_position: dict[str, tuple[str, str]] = {}
    category_fact_position: dict[str, tuple[str, str]] = {}
    for entity_idx, category_idx in enumerate(entity_to_category):
        entity_surface, category_surface = entity_token(entity_idx), category_token(category_idx)
        add_fact("instance_of", entity_surface, category_surface)
        entity_fact_position[entity_surface] = ("instance_of", category_surface)
    for category_idx, value_idx in enumerate(category_to_value):
        category_surface, value_surface = category_token(category_idx), value_token(value_idx)
        add_fact("has_property", category_surface, value_surface)
        category_fact_position[category_surface] = ("has_property", value_surface)

    fact_order = rng.permutation(len(fact_buffer)).tolist()
    ordered_facts = [fact_buffer[i] for i in fact_order]
    ordered_text = [fact_input[i] for i in fact_order]
    fact_id_for: dict[tuple[str, str], str] = {}
    for input_index, (relation, subject, object_, template_id) in enumerate(ordered_facts):
        fact_id = f"f{input_index:03d}"
        facts_gold.append(
            {
                "fact_id": fact_id,
                "input_index": input_index,
                "relation": relation,
                "subject": subject,
                "object": object_,
                "template_id": template_id,
            }
        )
        fact_id_for[(relation, subject)] = fact_id

    query_entities = [entity_token(i) for i in range(entity_count)]
    query_order = _rng_for_queries(seed, partition, entity_count, world_index).permutation(query_entities).tolist()
    question_template = template_defs["query"]
    questions: list[dict] = []
    answer_gold: list[dict] = []
    for entity_surface in query_order:
        query_id = f"q_{entity_surface}"
        query_text = question_template.format(ENTITY=entity_surface)
        questions.append({"query_id": query_id, "text": query_text})
        _, category_surface = entity_fact_position[entity_surface]
        _, value_surface = category_fact_position[category_surface]
        proof = [
            fact_id_for[("instance_of", entity_surface)],
            fact_id_for[("has_property", category_surface)],
        ]
        answer_gold.append(
            {
                "query_id": query_id,
                "entity": entity_surface,
                "answer": value_surface,
                "proof_fact_ids": proof,
            }
        )

    world_id = f"s{seed}_{partition}_n{entity_count}_w{world_index:06d}"
    return {
        "schema_version": 1,
        "study_id": SPEC["study_id"],
        "world_id": world_id,
        "world_index": world_index,
        "seed": seed,
        "partition": partition,
        "scale": {
            "entities": entity_count,
            "categories": category_count,
            "values": value_count,
        },
        "inputs": {"story": ordered_text, "questions": questions, "query_order": [q["query_id"] for q in questions]},
        "annotations": {"facts": facts_gold, "answers": answer_gold},
    }


def build_dataset_partition(partition: str, seed: int, output: Path, count_override: int | None = None) -> dict:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    counts = SPEC["world_counts_per_seed"]
    total = count_override if count_override is not None else counts[partition]
    if total % len(SCALE_ROWS):
        raise ValueError("world count must divide evenly across scales")
    worlds_per_scale = total // len(SCALE_ROWS)
    output.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    count = 0
    with output.open("xb") as stream:
        for entity_count in sorted(SCALE_ROWS):
            for world_index in range(worlds_per_scale):
                world = build_world(seed, partition, entity_count, world_index)
                line = json.dumps(world, sort_keys=True, separators=(",", ":")).encode("utf-8") + b"\n"
                stream.write(line)
                digest.update(line)
                count += 1
    return {"partition": partition, "seed": seed, "world_count": count, "path": str(output), "sha256": digest.hexdigest()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--partition", choices=PARTITIONS)
    parser.add_argument("--seed", type=int, choices=SPEC["partition_seeds"])
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--count-override",
        type=int,
        choices=[2],
        help="two-world-per-partition temporary mechanics fixture only (one world per scale)",
    )
    args = parser.parse_args()
    if not args.partition or args.seed is None or not args.output:
        parser.error("--partition, --seed, and --output are required outside fixture mode")
    if args.count_override is not None and args.partition == "confirmation":
        parser.error("confirmation count overrides are forbidden")
    if args.partition == "confirmation":
        parser.error("confirmation generation is disabled pending a separate pass certificate and gate finalizer")
    report = build_dataset_partition(args.partition, args.seed, args.output, args.count_override)
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
