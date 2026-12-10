#!/usr/bin/env python3
"""R104 deterministic synthetic corpus constructor.

The CLI writes fit only; the separately gated development writer imports the
in-memory constructor. Confirmation writing remains unavailable.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MANIFEST_PATH = ROOT / "experiments/r104_role_aware_pooling/template_manifest_v3.json"
RELATIONS = ("contains", "precedes", "assigned_to", "derived_from")
SCHEMAS = tuple(itertools.permutations(RELATIONS, 3))
FIT_COUNT = 12_000
SPLIT_COUNTS = {"fit": 12_000, "development": 4_800}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def cluster_rng(split: str, split_seed: int, cluster_index: int) -> random.Random:
    material = f"LRAR-R104-v1|{split}|{split_seed}|{cluster_index}".encode("utf-8")
    return random.Random(int(sha256_bytes(material), 16))


def entity_ids(split: str, split_seed: int, cluster_index: int) -> list[str]:
    ids = []
    for slot in range(16):
        material = f"LRAR-R104-v1|{split}|{split_seed}|{cluster_index}|entity|{slot}".encode("utf-8")
        ids.append("r104_" + sha256_bytes(material)[:12])
    if len(set(ids)) != 16:
        raise RuntimeError("entity hash collision within cluster")
    return ids


def indexed_closure(facts: list[tuple[str, str, str]], body1: str, body2: str, head: str) -> set[tuple[str, str, str]]:
    """Generator implementation: adjacency join indexed by first endpoint."""
    first: dict[str, set[str]] = {}
    second: dict[str, set[str]] = {}
    for relation, source, target in facts:
        if relation == body1:
            first.setdefault(source, set()).add(target)
        if relation == body2:
            second.setdefault(source, set()).add(target)
    return {
        (head, source, target)
        for source, middle_nodes in first.items()
        for middle in middle_nodes
        for target in second.get(middle, ())
    }


def _mention_order(text: str, source: str, target: str) -> bool:
    source_at, target_at = text.find(source), text.find(target)
    if source_at < 0 or target_at < 0 or source_at == target_at:
        raise ValueError("rendered fact must contain both exact entities once")
    if text.find(source, source_at + len(source)) >= 0 or text.find(target, target_at + len(target)) >= 0:
        raise ValueError("rendered fact repeats an entity")
    return source_at < target_at


def build_cluster(cluster_index: int, manifest: dict, split: str = "fit") -> dict:
    if split not in SPLIT_COUNTS or not 0 <= cluster_index < SPLIT_COUNTS[split]:
        raise ValueError(f"{split} cluster index is out of range or split is unsupported")
    split_seed = int(manifest["generation_contract"]["split_seeds"][split])
    rng = cluster_rng(split, split_seed, cluster_index)
    schema_index = cluster_index % len(SCHEMAS)
    body1, body2, head = SCHEMAS[schema_index]
    orientation_index = (cluster_index // len(SCHEMAS)) % 2
    reverse = bool(orientation_index)
    repetition = cluster_index // (2 * len(SCHEMAS))
    start_lineage = manifest["generation_contract"]["template_lineages"][split][0]
    lineage_count = len(manifest["generation_contract"]["template_lineages"][split])
    entities = entity_ids(split, split_seed, cluster_index)

    if reverse:
        a, middle, c = entities[2], entities[1], entities[0]
        d, alt_middle, f = entities[5], entities[4], entities[3]
    else:
        a, middle, c = entities[0], entities[1], entities[2]
        d, alt_middle, f = entities[3], entities[4], entities[5]

    specifications: list[tuple[str, str, str, str]] = [
        (body1, a, middle, "primary_first"),
        (body2, middle, c, "primary_second"),
        (body1, d, alt_middle, "alternate_first"),
        (body2, alt_middle, f, "alternate_second"),
    ]
    for relation_index, relation in enumerate(RELATIONS):
        forward = ((relation_index % 2 == 0) != reverse)
        left, right = entities[6 + 2 * relation_index:8 + 2 * relation_index]
        source, target = (left, right) if forward else (right, left)
        specifications.append((relation, source, target, "background"))

    occurrences: Counter[str] = Counter()
    facts = []
    for relation, source, target, role in specifications:
        relation_index = RELATIONS.index(relation)
        occurrence = occurrences[relation]
        occurrences[relation] += 1
        template_id = start_lineage + ((repetition + relation_index + occurrence) % lineage_count)
        template = manifest["fact_templates"][relation][template_id]
        text = template.format(a=source, b=target)
        facts.append({
            "fact_id": f"{split}-{split_seed}-{cluster_index}-f{len(facts)}",
            "text": text,
            "relation": relation,
            "source": source,
            "target": target,
            "source_first": _mention_order(text, source, target),
            "template_id": template_id,
            "template_occurrence_index": occurrence,
            "role": role,
        })

    rng.shuffle(facts)
    rule_template_id = start_lineage + ((repetition + schema_index + orientation_index) % lineage_count)
    rule_text = manifest["rule_templates"][rule_template_id].format(p1=body1, p2=body2, p3=head)
    rule = {
        "text": rule_text,
        "body1": body1,
        "body2": body2,
        "head": head,
        "template_id": rule_template_id,
    }

    true_query = (head, a, c, "TRUE", 1)
    unknown_query = (head, a, entities[15], "UNKNOWN", 0)
    derived = indexed_closure([(x["relation"], x["source"], x["target"]) for x in facts], body1, body2, head)
    if (head, a, c) not in derived or (head, a, entities[15]) in derived:
        raise RuntimeError("registered positive/unknown witness invariant failed")
    base_query_template = start_lineage + ((repetition + 3 * schema_index + orientation_index) % lineage_count)
    query_specs = [
        (true_query, base_query_template),
        (unknown_query, start_lineage + ((base_query_template - start_lineage + 1) % lineage_count)),
    ]
    queries = []
    for query_index, ((predicate, source, target, answer, proof_depth), template_id) in enumerate(query_specs):
        text = manifest["query_templates"][template_id].format(p=predicate, a=source, b=target)
        queries.append({
            "query_id": f"{split}-{split_seed}-{cluster_index}-q{query_index}",
            "text": text,
            "predicate": predicate,
            "source": source,
            "target": target,
            "answer": answer,
            "proof_depth": proof_depth,
            "template_id": template_id,
        })
    rng.shuffle(queries)
    return {
        "cluster_id": f"{split}-{split_seed}-{cluster_index}",
        "cluster_index": cluster_index,
        "seed": split_seed,
        "split": split,
        "schema_index": schema_index,
        "schema": [body1, body2, head],
        "orientation": "reverse" if reverse else "forward",
        "entities": entities,
        "rule": rule,
        "facts": facts,
        "queries": queries,
    }


def write_fit(output: Path, manifest: dict) -> dict:
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as handle:
        for cluster_index in range(FIT_COUNT):
            handle.write(json.dumps(build_cluster(cluster_index, manifest), ensure_ascii=False, sort_keys=True) + "\n")
    return {
        "status": "FIT_SPLIT_WRITTEN",
        "split": "fit",
        "clusters": FIT_COUNT,
        "sha256": sha256_file(output),
        "manifest_sha256": sha256_file(MANIFEST_PATH),
        "generator_sha256": sha256_file(Path(__file__)),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--split", choices=("fit",), default="fit")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST_PATH.read_text())
    report = write_fit(args.output if args.output.is_absolute() else ROOT / args.output, manifest)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
