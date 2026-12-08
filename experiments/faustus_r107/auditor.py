"""Independent input and candidate-collision auditor for R107.

This module imports neither the generator, marker DFA, nor generator constants.
Its path evaluator applies one relation token at a time and computes D* as a
standalone graph closure. The source-derived Table-2/Table-3 specification is
necessarily shared; this is algorithmically independent, not semantic gold.
"""
from __future__ import annotations

from collections import defaultdict, deque
import hashlib
import json
import re
from collections import Counter
from typing import Iterable, Mapping, Sequence


FIELDS = frozenset({
    "schema", "node_count", "primitive_facts", "marker_origins",
    "candidate_targets", "density", "split", "cluster_root_seed",
    "graph_index", "graph_uid",
})
SCHEMA = "r107-graph-v1"
RELATIONS = ("I", "D", "S", "C", "F", "V")
RELATION_RANK = {name: i for i, name in enumerate(RELATIONS)}
PATHS = {
    "Elaboration": (("I", 0), ("D*", 0), ("S", 0), ("C", 0), ("D*", 0)),
    "Ref": (("I", 0), ("D*", 0)),
    "Filler": (("F", 1), ("S", 1), ("I", 0), ("D*", 0)),
    "View": (("I", 0), ("D*", 0), ("V", 0), ("D*", 0), ("C", 1)),
    "Constraint": (("I", 0), ("D*", 0), ("S", 0)),
}
CLASS_ORDER = (
    "Double Elaboration", "Elaboration", "Reference Resolution",
    "View Application", "Concretion", "Relation Concretion",
)
COLLISIONS = {
    frozenset(("Elaboration", "Elaboration")): ("Double Elaboration",),
    frozenset(("Elaboration", "Ref")): ("Elaboration",),
    frozenset(("Ref", "Ref")): ("Reference Resolution",),
    frozenset(("Constraint", "View")): ("View Application",),
    frozenset(("Elaboration", "Filler")): ("Concretion", "Relation Concretion"),
}
MARKER_RE = re.compile(r"m\d{2}\Z")
SPLITS = {"fit", "dev", "confirm"}
SPLIT_SEEDS = {
    "fit": set(range(107011, 107031)),
    "dev": set(range(107101, 107121)),
    "confirm": set(range(107201, 107221)),
}


def _int(value: object, field: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{field} must be an integer >= {minimum}")
    return value


def canonical_input_bytes(record: Mapping) -> bytes:
    """Validate and serialize the declared input schema without generator code."""
    if set(record) != FIELDS:
        raise ValueError("input field set mismatch")
    if record["schema"] != SCHEMA:
        raise ValueError("schema mismatch")
    n = _int(record["node_count"], "node_count", 1)
    if record["density"] not in ("sparse", "dense"):
        raise ValueError("invalid density")
    if record["split"] not in SPLITS:
        raise ValueError("invalid split")
    seed = _int(record["cluster_root_seed"], "cluster_root_seed")
    index = _int(record["graph_index"], "graph_index")
    if record["graph_uid"] != f"{record['split']}/{seed}/{index}":
        raise ValueError("graph_uid mismatch")

    facts = []
    fact_set = set()
    for row in record["primitive_facts"]:
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError("primitive fact must contain source,label,target")
        source, label, target = row
        source = _int(source, "fact source")
        target = _int(target, "fact target")
        if source >= n or target >= n or source == target or label not in RELATION_RANK:
            raise ValueError("invalid primitive fact")
        fact = (source, label, target)
        if fact in fact_set:
            raise ValueError("duplicate primitive fact")
        fact_set.add(fact)
        facts.append(fact)
    facts.sort(key=lambda fact: (fact[0], RELATION_RANK[fact[1]], fact[2]))

    origins, marker_ids, origin_nodes = [], set(), set()
    for row in record["marker_origins"]:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("marker origin must contain marker ID and node ID")
        marker, node = row
        node = _int(node, "origin node")
        if not isinstance(marker, str) or not MARKER_RE.fullmatch(marker):
            raise ValueError("invalid marker ID")
        if marker in marker_ids or node in origin_nodes or node >= n:
            raise ValueError("duplicate or out-of-range origin")
        marker_ids.add(marker)
        origin_nodes.add(node)
        origins.append((marker, node))
    if not origins:
        raise ValueError("no marker origins")
    origins.sort()

    targets = []
    for value in record["candidate_targets"]:
        node = _int(value, "candidate target")
        if node >= n or node in origin_nodes:
            raise ValueError("invalid candidate target")
        targets.append(node)
    if len(targets) != len(set(targets)):
        raise ValueError("duplicate candidate target")
    targets.sort()

    normalized = {
        "schema": SCHEMA,
        "node_count": n,
        "primitive_facts": [list(row) for row in facts],
        "marker_origins": [list(row) for row in origins],
        "candidate_targets": targets,
        "density": record["density"],
        "split": record["split"],
        "cluster_root_seed": seed,
        "graph_index": index,
        "graph_uid": record["graph_uid"],
    }
    return json.dumps(normalized, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def audit_protocol_shape(record: Mapping) -> dict:
    """Apply fixed R107 dimensions, split seed/index and density edge counts."""
    raw = canonical_input_bytes(record)
    if record["node_count"] != 80:
        raise ValueError("R107 node_count must equal 80")
    expected_markers = {f"m{i:02d}" for i in range(12)}
    if {marker for marker, _node in record["marker_origins"]} != expected_markers:
        raise ValueError("R107 requires exactly marker IDs m00..m11")
    if len(record["candidate_targets"]) != 16:
        raise ValueError("R107 requires 16 candidate targets")
    if record["cluster_root_seed"] not in SPLIT_SEEDS[record["split"]] or record["graph_index"] not in range(25):
        raise ValueError("seed/index outside the frozen draft split ranges")
    wanted_facts = {"sparse": 160, "dense": 640}[record["density"]]
    if len(record["primitive_facts"]) != wanted_facts:
        raise ValueError("primitive-fact count does not match density")
    return {"canonical_sha256": hashlib.sha256(raw).hexdigest(), "facts": wanted_facts, "protocol_shape": "PASS"}


def _colored_graph(record: Mapping):
    import networkx as nx

    graph = nx.MultiDiGraph()
    origins = {node for _marker, node in record["marker_origins"]}
    targets = set(record["candidate_targets"])
    if origins & targets:
        raise ValueError("origin and target roles overlap")
    for node in range(record["node_count"]):
        role = "origin" if node in origins else "candidate" if node in targets else "other"
        graph.add_node(node, role=role)
    for source, label, target in record["primitive_facts"]:
        graph.add_edge(source, target, label=label)
    return nx, graph


def _role_wl_hash(record: Mapping) -> str:
    nx, multi = _colored_graph(record)
    simple = nx.DiGraph()
    simple.add_nodes_from((node, dict(attrs)) for node, attrs in multi.nodes(data=True))
    pair_labels = defaultdict(list)
    for source, target, attrs in multi.edges(data=True):
        pair_labels[(source, target)].append(attrs["label"])
    for (source, target), labels in pair_labels.items():
        simple.add_edge(source, target, labels=",".join(sorted(labels, key=RELATION_RANK.__getitem__)))
    digest = nx.weisfeiler_lehman_graph_hash(
        simple, node_attr="role", edge_attr="labels", iterations=4, digest_size=32,
    )
    return f"{len(simple)}:{simple.number_of_edges()}:{digest}"


def role_preserving_isomorphism(record_a: Mapping, record_b: Mapping) -> dict[int, int] | None:
    """Exact directed, relation-labeled VF2 map with origin/target role colors."""
    nx, graph_a = _colored_graph(record_a)
    _, graph_b = _colored_graph(record_b)
    if graph_a.number_of_nodes() != graph_b.number_of_nodes() or graph_a.number_of_edges() != graph_b.number_of_edges():
        return None
    if _role_wl_hash(record_a) != _role_wl_hash(record_b):
        return None

    def node_match(left, right):
        return left.get("role") == right.get("role")

    def edge_match(left, right):
        return Counter(edge["label"] for edge in left.values()) == Counter(edge["label"] for edge in right.values())

    matcher = nx.algorithms.isomorphism.MultiDiGraphMatcher(
        graph_a, graph_b, node_match=node_match, edge_match=edge_match,
    )
    return next(matcher.isomorphisms_iter(), None)


def duplicate_pairs(records: Sequence[Mapping]) -> list[tuple[int, int, str]]:
    """Find exact-byte or role-isomorphic duplicates within/across supplied splits."""
    buckets: dict[str, list[tuple[int, Mapping]]] = defaultdict(list)
    exact: dict[str, int] = {}
    seen_uids: dict[str, int] = {}
    duplicates = []
    for index, record in enumerate(records):
        canonical = canonical_input_bytes(record)
        graph_hash = hashlib.sha256(canonical).hexdigest()
        uid = record["graph_uid"]
        if uid in seen_uids:
            duplicates.append((seen_uids[uid], index, "duplicate_graph_uid"))
        else:
            seen_uids[uid] = index
        if graph_hash in exact:
            duplicates.append((exact[graph_hash], index, "identical_canonical_bytes"))
            continue
        exact[graph_hash] = index
        role_hash = _role_wl_hash(record)
        for prior_index, prior_record in buckets[role_hash]:
            if role_preserving_isomorphism(prior_record, record) is not None:
                duplicates.append((prior_index, index, "role_preserving_isomorphism"))
        buckets[role_hash].append((index, record))
    return duplicates


def _adjacency(facts: Iterable[Sequence]) -> dict[int, list[tuple[str, int, int]]]:
    graph: dict[int, list[tuple[str, int, int]]] = defaultdict(list)
    for source, label, target in facts:
        graph[source].append((label, 0, target))
        graph[target].append((label, 1, source))
    return graph


def _ends_after_pattern(graph: Mapping[int, Sequence[tuple[str, int, int]]], start: int, pattern) -> set[int]:
    frontier = {start}
    for label, inverse in pattern:
        if label == "D*":
            closure = set(frontier)
            queue = deque(frontier)
            while queue:
                node = queue.popleft()
                for edge_label, edge_inverse, neighbour in graph.get(node, ()):
                    if edge_label == "D" and edge_inverse == inverse and neighbour not in closure:
                        closure.add(neighbour)
                        queue.append(neighbour)
            frontier = closure
        else:
            frontier = {
                neighbour
                for node in frontier
                for edge_label, edge_inverse, neighbour in graph.get(node, ())
                if edge_label == label and edge_inverse == inverse
            }
        if not frontier:
            break
    return frontier


def enumerate_halves(record: Mapping) -> set[tuple[str, int, str]]:
    """Independent per-pattern relation closure; emits (marker,node,property)."""
    graph = _adjacency(record["primitive_facts"])
    accepted = set()
    for marker, origin in record["marker_origins"]:
        for property_name, pattern in PATHS.items():
            accepted.update((marker, node, property_name) for node in _ends_after_pattern(graph, origin, pattern))
    return accepted


def query_classes(halves: Iterable[tuple[str, int, str]], query: tuple[str, str, int]) -> tuple[str, ...]:
    left_marker, right_marker, target = query
    left_properties = {prop for marker, node, prop in halves if marker == left_marker and node == target}
    right_properties = {prop for marker, node, prop in halves if marker == right_marker and node == target}
    proposals = set()
    for left in left_properties:
        for right in right_properties:
            proposals.update(COLLISIONS.get(frozenset((left, right)), ()))
    return tuple(label for label in CLASS_ORDER if label in proposals)


def candidate_vector(record: Mapping, query: tuple[str, str, int], halves=None) -> tuple[bool, ...]:
    if len(query) != 3:
        raise ValueError("query must have three fields")
    left, right, target = query
    origin_map = dict(record["marker_origins"])
    if left not in origin_map or right not in origin_map or left >= right:
        raise ValueError("query markers must be known, distinct and sorted")
    if target not in set(record["candidate_targets"]):
        raise ValueError("query target is not designated")
    accepted = enumerate_halves(record) if halves is None else halves
    classes = set(query_classes(accepted, query))
    return tuple(name in classes for name in CLASS_ORDER)
