"""R107 candidate-collision graph generator (disabled prototype; registration pending).

Do not invoke ``generate_record`` for registered split seeds until the exact
source/code commit passes independent review and the full resource gate clears.
The generator deliberately does not import the regex oracle or marker DFA.
The production seed namespace is unset, and ``generate_record`` is fail-closed.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any

from .contracts import (
    LABEL_ORDER,
    SCHEMA,
    SHA256CounterStream,
    canonical_graph_bytes,
    fisher_yates_permutation,
)


NODE_COUNT = 80
ORIGIN_NODES = tuple(range(12))
CANDIDATE_TARGETS = tuple(range(12, 28))
NOISE_FACTS_PER_DENSITY = {"sparse": 160, "dense": 640}
NOISE_UNIVERSE_SIZE = NODE_COUNT * len(LABEL_ORDER) * (NODE_COUNT - 1)

# (property_name, inverse-traversal) pairs; D* occupies one stream draw slot.
PATH_PATTERNS = {
    "Elaboration": (("I", False), ("D*", False), ("S", False), ("C", False), ("D*", False)),
    "Ref": (("I", False), ("D*", False)),
    "Filler": (("F", True), ("S", True), ("I", False), ("D*", False)),
    "View": (("I", False), ("D*", False), ("V", False), ("D*", False), ("C", True)),
    "Constraint": (("I", False), ("D*", False), ("S", False)),
}
PROPERTY_ORDER = {name: index for index, name in enumerate(("Elaboration", "Ref", "Filler", "View", "Constraint"))}

# (left property, right property, left marker, right marker, target, outputs)
WITNESS_PAIRINGS = (
    ("Elaboration", "Elaboration", "m00", "m01", 12, ("Double Elaboration",)),
    ("Elaboration", "Ref", "m02", "m03", 13, ("Elaboration",)),
    ("Ref", "Ref", "m04", "m05", 14, ("Reference Resolution",)),
    ("Constraint", "View", "m06", "m07", 15, ("View Application",)),
    ("Elaboration", "Filler", "m08", "m09", 16, ("Concretion", "Relation Concretion")),
)
MARKER_ORIGINS = tuple((f"m{i:02d}", i) for i in range(12))
TARGET_ROLE_NODES = CANDIDATE_TARGETS
PROTOTYPE_SPLIT_SEED_START = {"fit": 307011, "dev": 307101, "confirm": 307201}
REGISTERED_GENERATION_ENABLED = False


def density_for_id(split: str, root_seed: int, graph_index: int) -> str:
    """Prototype-only allocation; the production seed namespace is not frozen."""
    if split not in PROTOTYPE_SPLIT_SEED_START or not PROTOTYPE_SPLIT_SEED_START[split] <= root_seed < PROTOTYPE_SPLIT_SEED_START[split] + 20:
        raise ValueError("seed outside quarantined prototype split range")
    if isinstance(graph_index, bool) or not isinstance(graph_index, int) or not 0 <= graph_index < 25:
        raise ValueError("graph_index must be in 0..24")
    cluster_ordinal = root_seed - PROTOTYPE_SPLIT_SEED_START[split]
    return "sparse" if (graph_index + cluster_ordinal) % 2 == 0 else "dense"


@dataclass(frozen=True)
class PathInstance:
    pairing_index: int
    side_index: int
    property_name: str
    marker_id: str
    origin_node: int
    target_node: int


def ordered_path_instances() -> tuple[PathInstance, ...]:
    rows = []
    for pairing_index, pairing in enumerate(WITNESS_PAIRINGS):
        left_property, right_property, left_marker, right_marker, target, _outputs = pairing
        origins = dict(MARKER_ORIGINS)
        rows.append(PathInstance(pairing_index, 0, left_property, left_marker, origins[left_marker], target))
        rows.append(PathInstance(pairing_index, 1, right_property, right_marker, origins[right_marker], target))
    return tuple(sorted(rows, key=lambda row: (PROPERTY_ORDER[row.property_name], row.pairing_index, row.side_index)))


def primitive_fact_from_universe_index(index: int) -> tuple[int, str, int]:
    if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < NOISE_UNIVERSE_SIZE:
        raise ValueError("noise universe index out of range")
    source, remainder = divmod(index, len(LABEL_ORDER) * (NODE_COUNT - 1))
    label_rank, target_offset = divmod(remainder, NODE_COUNT - 1)
    target = target_offset + int(target_offset >= source)
    return source, LABEL_ORDER[label_rank], target


def invert_permutation(new_to_old: list[int]) -> list[int]:
    if sorted(new_to_old) != list(range(len(new_to_old))):
        raise ValueError("new_to_old must be a permutation of 0..N-1")
    old_to_new = [0] * len(new_to_old)
    for new_id, old_id in enumerate(new_to_old):
        old_to_new[old_id] = new_id
    return old_to_new


def expand_path_tokens(path: PathInstance, stream: SHA256CounterStream) -> tuple[tuple[str, bool], ...]:
    expanded = []
    for label, inverse in PATH_PATTERNS[path.property_name]:
        if label == "D*":
            expanded.extend(("D", inverse) for _ in range(stream.randbelow(3)))
        else:
            expanded.append((label, inverse))
    return tuple(expanded)


def emit_path_facts(
    path: PathInstance,
    tokens: tuple[tuple[str, bool], ...],
    first_interior_node: int,
) -> tuple[list[tuple[int, str, int]], int, list[int]]:
    if not tokens:
        raise ValueError("Table-2 path must contain at least one traversal")
    node = path.origin_node
    next_interior = first_interior_node
    facts = []
    interiors = []
    for step, (label, inverse) in enumerate(tokens):
        last = step == len(tokens) - 1
        if last:
            target = path.target_node
        else:
            target = next_interior
            interiors.append(target)
            next_interior += 1
        facts.append((target, label, node) if inverse else (node, label, target))
        node = target
    return facts, next_interior, interiors


def _base_record(density: str, split: str, root_seed: int, graph_index: int, facts: set[tuple[int, str, int]]) -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "node_count": NODE_COUNT,
        "primitive_facts": [list(row) for row in sorted(facts)],
        "marker_origins": [list(row) for row in MARKER_ORIGINS],
        "candidate_targets": list(TARGET_ROLE_NODES),
        "density": density,
        "split": split,
        "cluster_root_seed": root_seed,
        "graph_index": graph_index,
        "graph_uid": f"{split}/{root_seed}/{graph_index}",
    }


def generate_record(density: str, split: str, root_seed: int, graph_index: int) -> tuple[dict, dict]:
    """Generate one R107-format record and its non-label provenance manifest.

    This callable is intentionally not used by the current hand-fixture runner.
    Calling it for registered split IDs is prohibited until preregistration and
    independent exact-commit review are complete.
    """
    if not REGISTERED_GENERATION_ENABLED:
        raise RuntimeError("R107 record generation is disabled until independent review and preregistration clear")
    if density not in NOISE_FACTS_PER_DENSITY:
        raise ValueError("density must be sparse or dense")
    if density != density_for_id(split, root_seed, graph_index):
        raise ValueError("density does not match the unique graph-ID allocation rule")
    target_fact_count = NOISE_FACTS_PER_DENSITY[density]
    streams = {
        name: SHA256CounterStream(split, root_seed, graph_index, name)
        for name in ("witness_lengths", "noise_facts", "node_permutation")
    }
    facts: set[tuple[int, str, int]] = set()
    next_interior = 28
    witness_manifest = []
    for path in ordered_path_instances():
        tokens = expand_path_tokens(path, streams["witness_lengths"])
        path_facts, next_interior, interiors = emit_path_facts(path, tokens, next_interior)
        if any(fact in facts for fact in path_facts):
            raise AssertionError("witness path inserted a duplicate primitive fact")
        facts.update(path_facts)
        witness_manifest.append({
            "pairing_index": path.pairing_index,
            "side_index": path.side_index,
            "property": path.property_name,
            "marker_id": path.marker_id,
            "origin_node_pre_permutation": path.origin_node,
            "target_node_pre_permutation": path.target_node,
            "tokens": [[label, inverse] for label, inverse in tokens],
            "interior_nodes_pre_permutation": interiors,
        })
    witness_fact_count = len(facts)
    if next_interior > NODE_COUNT:
        raise ValueError("witness paths exceed available node pool")
    if len(facts) > target_fact_count:
        raise ValueError("witnesses exceed requested fact count")

    attempted_noise_indices = []
    while len(facts) < target_fact_count:
        draw = streams["noise_facts"].randbelow(NOISE_UNIVERSE_SIZE)
        attempted_noise_indices.append(draw)
        fact = primitive_fact_from_universe_index(draw)
        if fact in facts:
            continue
        facts.add(fact)

    pre_permutation_record = _base_record(density, split, root_seed, graph_index, facts)
    pre_hash = hashlib.sha256(canonical_graph_bytes(pre_permutation_record)).hexdigest()
    new_to_old = fisher_yates_permutation(NODE_COUNT, streams["node_permutation"])
    old_to_new = invert_permutation(new_to_old)
    permuted_facts = {
        (old_to_new[source], label, old_to_new[target])
        for source, label, target in facts
    }
    permuted_origins = [(marker_id, old_to_new[node]) for marker_id, node in MARKER_ORIGINS]
    permuted_targets = [old_to_new[node] for node in TARGET_ROLE_NODES]
    record = _base_record(density, split, root_seed, graph_index, permuted_facts)
    record["marker_origins"] = [list(row) for row in permuted_origins]
    record["candidate_targets"] = permuted_targets
    post_hash = hashlib.sha256(canonical_graph_bytes(record)).hexdigest()
    record = json.loads(canonical_graph_bytes(record))

    manifest = {
        "status": "ONE_RECORD_GENERATED_BY_CALLER; NOT_A_DATASET_OR_REGISTERED_SPLIT",
        "graph_uid": record["graph_uid"],
        "density": density,
        "target_fact_count": target_fact_count,
        "witness_pairings": [
            {"pairing_index": i, "markers": [row[2], row[3]], "target_pre_permutation": row[4], "outputs": list(row[5])}
            for i, row in enumerate(WITNESS_PAIRINGS)
        ],
        "witness_paths": witness_manifest,
        "noise_draw_indices": attempted_noise_indices,
        "noise_rejected_existing_fact_count": len(attempted_noise_indices) - (target_fact_count - witness_fact_count),
        "node_permutation_new_to_old": new_to_old,
        "node_permutation_old_to_new": old_to_new,
        "pre_permutation_graph_sha256": pre_hash,
        "post_permutation_graph_sha256": post_hash,
        "stream_summaries": {name: stream.summary() for name, stream in streams.items()},
    }
    return record, manifest
