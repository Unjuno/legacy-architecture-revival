"""Data-free deterministic and independent-oracle contracts for R107.

This module is not a dataset generator. It contains pure serialization, RNG,
query, graph-channel, regex-oracle and duplicate-check helpers. The oracle is
implemented from regex positions and does not import the marker DFA tables.
"""
from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
import hashlib
import json
import re
from typing import Iterable, Mapping, Sequence


SCHEMA = "r107-graph-v1"
LABEL_ORDER = ("I", "D", "S", "C", "F", "V")
LABEL_RANK = {label: rank for rank, label in enumerate(LABEL_ORDER)}
OUTPUT_CLASSES = (
    "Double Elaboration",
    "Elaboration",
    "Reference Resolution",
    "View Application",
    "Concretion",
    "Relation Concretion",
)
REGEX_PATHS = {
    "Elaboration": (("I", False), ("D*", False), ("S", False), ("C", False), ("D*", False)),
    "Ref": (("I", False), ("D*", False)),
    "Filler": (("F", True), ("S", True), ("I", False), ("D*", False)),
    "View": (("I", False), ("D*", False), ("V", False), ("D*", False), ("C", True)),
    "Constraint": (("I", False), ("D*", False), ("S", False)),
}
TABLE3 = {
    frozenset(("Elaboration", "Elaboration")): ("Double Elaboration",),
    frozenset(("Elaboration", "Ref")): ("Elaboration",),
    frozenset(("Ref", "Ref")): ("Reference Resolution",),
    frozenset(("Constraint", "View")): ("View Application",),
    frozenset(("Elaboration", "Filler")): ("Concretion", "Relation Concretion"),
}
SPLITS = frozenset(("fit", "dev", "confirm"))
MARKER_RE = re.compile(r"m\d{2}\Z")
GRAPH_FIELDS = frozenset((
    "schema", "node_count", "primitive_facts", "marker_origins",
    "candidate_targets", "density", "split", "cluster_root_seed",
    "graph_index", "graph_uid",
))


def _strict_int(value: object, name: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


@dataclass
class SHA256CounterStream:
    """Unbiased SHA-256 counter stream exactly as specified in R107 amendment 002."""

    split_name: str
    cluster_root_seed: int
    graph_index: int
    component_name: str

    def __post_init__(self) -> None:
        if self.split_name not in SPLITS:
            raise ValueError(f"unknown split name: {self.split_name!r}")
        _strict_int(self.cluster_root_seed, "cluster_root_seed")
        _strict_int(self.graph_index, "graph_index")
        if not self.component_name or "|" in self.component_name:
            raise ValueError("component_name must be nonempty and may not contain '|'")
        key_text = (
            f"r107-rng-v1 | {self.split_name} | {self.cluster_root_seed} | "
            f"{self.graph_index} | {self.component_name}"
        )
        self.stream_key = hashlib.sha256(key_text.encode("utf-8")).digest()
        self.counter = 0
        self.draw_count = 0
        self.rejected_blocks = 0

    def _next_u256(self) -> int:
        if self.counter >= 1 << 64:
            raise OverflowError("SHA-256 counter exhausted uint64 range")
        block = hashlib.sha256(self.stream_key + self.counter.to_bytes(8, "big")).digest()
        self.counter += 1
        return int.from_bytes(block, "big")

    def randbelow(self, n: int) -> int:
        _strict_int(n, "n", minimum=1)
        self.draw_count += 1
        limit = ((1 << 256) // n) * n
        while True:
            value = self._next_u256()
            if value < limit:
                return value % n
            self.rejected_blocks += 1

    def summary(self) -> dict:
        return {
            "stream_key_sha256": self.stream_key.hex(),
            "counter_blocks_consumed": self.counter,
            "randbelow_calls": self.draw_count,
            "rejected_blocks": self.rejected_blocks,
        }


def fisher_yates_permutation(size: int, stream: SHA256CounterStream) -> list[int]:
    _strict_int(size, "size", minimum=1)
    values = list(range(size))
    for i in range(size - 1, 0, -1):
        j = stream.randbelow(i + 1)
        values[i], values[j] = values[j], values[i]
    return values


def canonical_graph_bytes(record: Mapping) -> bytes:
    """Validate and serialize an R107 graph input using canonical JSON bytes."""
    if set(record) != GRAPH_FIELDS:
        raise ValueError(f"graph fields mismatch: expected={sorted(GRAPH_FIELDS)} got={sorted(record)}")
    if record["schema"] != SCHEMA:
        raise ValueError("unsupported graph schema")
    n = _strict_int(record["node_count"], "node_count", minimum=1)
    density = record["density"]
    split = record["split"]
    if density not in ("sparse", "dense"):
        raise ValueError("density must be sparse or dense")
    if split not in SPLITS:
        raise ValueError("invalid split")
    root_seed = _strict_int(record["cluster_root_seed"], "cluster_root_seed")
    graph_index = _strict_int(record["graph_index"], "graph_index")
    if record["graph_uid"] != f"{split}/{root_seed}/{graph_index}":
        raise ValueError("graph_uid does not match split/seed/index")

    facts = []
    seen_facts = set()
    for row in record["primitive_facts"]:
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError("each primitive fact must be [source,label,target]")
        source = _strict_int(row[0], "fact source")
        label = row[1]
        target = _strict_int(row[2], "fact target")
        if source >= n or target >= n or source == target:
            raise ValueError("fact endpoints must be distinct valid node IDs")
        if label not in LABEL_RANK:
            raise ValueError(f"unknown primitive relation label: {label!r}")
        fact = (source, label, target)
        if fact in seen_facts:
            raise ValueError(f"duplicate primitive fact: {fact}")
        seen_facts.add(fact)
        facts.append(fact)
    facts.sort(key=lambda x: (x[0], LABEL_RANK[x[1]], x[2]))

    origins = []
    seen_marker_ids, seen_origin_nodes = set(), set()
    for row in record["marker_origins"]:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("marker_origins rows must be [marker_id,node_id]")
        marker_id = row[0]
        node_id = _strict_int(row[1], "origin node")
        if not isinstance(marker_id, str) or not MARKER_RE.fullmatch(marker_id):
            raise ValueError(f"invalid marker ID: {marker_id!r}")
        if node_id >= n or marker_id in seen_marker_ids or node_id in seen_origin_nodes:
            raise ValueError("marker IDs and origin nodes must be unique valid values")
        seen_marker_ids.add(marker_id)
        seen_origin_nodes.add(node_id)
        origins.append((marker_id, node_id))
    if not origins:
        raise ValueError("at least one marker origin is required")
    origins.sort(key=lambda x: x[0])

    targets = []
    for value in record["candidate_targets"]:
        target = _strict_int(value, "candidate target")
        if target >= n or target in seen_origin_nodes:
            raise ValueError("candidate targets must be valid and disjoint from origins")
        targets.append(target)
    if len(targets) != len(set(targets)):
        raise ValueError("candidate targets must be unique")
    targets.sort()

    canonical = {
        "schema": SCHEMA,
        "node_count": n,
        "primitive_facts": [list(fact) for fact in facts],
        "marker_origins": [list(row) for row in origins],
        "candidate_targets": targets,
        "density": density,
        "split": split,
        "cluster_root_seed": root_seed,
        "graph_index": graph_index,
        "graph_uid": record["graph_uid"],
    }
    return json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def canonical_graph_sha256(record: Mapping) -> str:
    return hashlib.sha256(canonical_graph_bytes(record)).hexdigest()


def enumerate_queries(marker_origins: Mapping[str, int], candidate_targets: Iterable[int]) -> list[tuple[str, str, int]]:
    markers = sorted(marker_origins)
    targets = sorted({_strict_int(t, "candidate target") for t in candidate_targets})
    if len(markers) < 2:
        raise ValueError("at least two marker IDs are required")
    if any(not MARKER_RE.fullmatch(m) for m in markers):
        raise ValueError("invalid marker ID")
    queries = [(markers[i], markers[j], t)
               for i in range(len(markers)) for j in range(i + 1, len(markers))
               for t in targets]
    return queries


def query_digest(graph_sha256: str, query: tuple[str, str, int]) -> bytes:
    if not re.fullmatch(r"[0-9a-f]{64}", graph_sha256):
        raise ValueError("graph_sha256 must be 64 lowercase hexadecimal characters")
    if not isinstance(query, tuple) or len(query) != 3:
        raise ValueError("query must be (marker_id_a,marker_id_b,target_node_id)")
    marker_a, marker_b, target = query
    if not (MARKER_RE.fullmatch(marker_a) and MARKER_RE.fullmatch(marker_b) and marker_a < marker_b):
        raise ValueError("query marker IDs must be distinct and lexicographically ordered")
    _strict_int(target, "query target")
    payload = json.dumps(
        [graph_sha256, marker_a, marker_b, target],
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")
    return hashlib.sha256(b"r107-query-v1\0" + payload).digest()


def hash_ordered_queries(graph_sha256: str, queries: Iterable[tuple[str, str, int]]) -> list[tuple[str, str, int]]:
    rows = list(queries)
    unique = set(rows)
    if len(unique) != len(rows):
        raise ValueError("duplicate query tuples")
    return sorted(unique, key=lambda query: (query_digest(graph_sha256, query), query))


def select_hash_queries(graph_sha256: str, queries: Iterable[tuple[str, str, int]], q: int) -> list[tuple[str, str, int]]:
    _strict_int(q, "q", minimum=1)
    ordered = hash_ordered_queries(graph_sha256, queries)
    if q > len(ordered):
        raise ValueError("Q exceeds query count")
    return ordered[:q]


def select_fit_rows(
    graph_sha256: str,
    gold_by_query: Mapping[tuple[str, str, int], Sequence[bool]],
    negative_limit: int = 256,
) -> list[tuple[str, str, int]]:
    """Return all positive rows and hash-first all-zero rows, fit split only."""
    _strict_int(negative_limit, "negative_limit")
    positives, negatives = [], []
    for query, vector in gold_by_query.items():
        if len(vector) != len(OUTPUT_CLASSES):
            raise ValueError("gold vector must contain six bits")
        if any(not isinstance(bit, bool) for bit in vector):
            raise ValueError("gold vector must contain boolean bits")
        if any(vector):
            positives.append(query)
        else:
            negatives.append(query)
    positive_order = hash_ordered_queries(graph_sha256, positives)
    negative_order = hash_ordered_queries(graph_sha256, negatives)
    return sorted(positive_order + negative_order[:negative_limit])


def positive_class_weights(gold_vectors: Iterable[Sequence[bool]]) -> tuple[float, ...]:
    rows = [tuple(vector) for vector in gold_vectors]
    if not rows or any(len(row) != len(OUTPUT_CLASSES) for row in rows):
        raise ValueError("fit rows must contain nonempty six-bit vectors")
    if any(not isinstance(bit, bool) for row in rows for bit in row):
        raise ValueError("fit vectors must contain boolean bits")
    weights = []
    for column in range(len(OUTPUT_CLASSES)):
        positives = sum(row[column] for row in rows)
        negatives = len(rows) - positives
        if positives == 0:
            raise ValueError(f"zero positive examples for {OUTPUT_CLASSES[column]}")
        weights.append(min(10.0, negatives / positives))
    return tuple(weights)


def primitive_facts_to_traversal_graph(
    facts: Iterable[tuple[int, str, int]], node_count: int,
) -> dict[int, list[tuple[str, bool, int]]]:
    """Project each directed fact to forward and inverse traversal channels."""
    node_count = _strict_int(node_count, "node_count", minimum=1)
    graph = {node: [] for node in range(node_count)}
    seen = set()
    for source, label, target in facts:
        source = _strict_int(source, "fact source")
        target = _strict_int(target, "fact target")
        if source >= node_count or target >= node_count or source == target or label not in LABEL_RANK:
            raise ValueError("invalid primitive fact")
        fact = (source, label, target)
        if fact in seen:
            raise ValueError(f"duplicate primitive fact: {fact}")
        seen.add(fact)
        graph[source].append((label, False, target))
        graph[target].append((label, True, source))
    for edges in graph.values():
        edges.sort(key=lambda x: (LABEL_RANK[x[0]], x[1], x[2]))
    return graph


def regex_position_oracle(
    graph: Mapping[int, Iterable[tuple[str, bool, int]]],
    origins: Mapping[str, int],
) -> set[tuple[str, int, str]]:
    """Independent Table-2 recognizer using regex positions and D* epsilon/loop arcs."""
    accepted: set[tuple[str, int, str]] = set()
    for marker, origin in origins.items():
        for property_name, pattern in REGEX_PATHS.items():
            queue = deque(((origin, 0),))
            visited = {(origin, 0)}
            while queue:
                node, position = queue.popleft()
                if position == len(pattern):
                    accepted.add((marker, node, property_name))
                    continue
                label, inverse = pattern[position]
                if label == "D*":
                    epsilon = (node, position + 1)
                    if epsilon not in visited:
                        visited.add(epsilon)
                        queue.append(epsilon)
                    for edge_label, edge_inverse, target in graph.get(node, ()):
                        if edge_label == "D" and edge_inverse is inverse:
                            state = (target, position)
                            if state not in visited:
                                visited.add(state)
                                queue.append(state)
                else:
                    for edge_label, edge_inverse, target in graph.get(node, ()):
                        if edge_label == label and edge_inverse is inverse:
                            state = (target, position + 1)
                            if state not in visited:
                                visited.add(state)
                                queue.append(state)
    return accepted


def table3_classes_for_query(
    accepted: Iterable[tuple[str, int, str]],
    query: tuple[str, str, int],
) -> tuple[str, ...]:
    marker_a, marker_b, target = query
    props_a = {prop for marker, node, prop in accepted if marker == marker_a and node == target}
    props_b = {prop for marker, node, prop in accepted if marker == marker_b and node == target}
    classes = set()
    for property_a in props_a:
        for property_b in props_b:
            classes.update(TABLE3.get(frozenset((property_a, property_b)), ()))
    return tuple(label for label in OUTPUT_CLASSES if label in classes)


def table3_bits_for_query(
    accepted: Iterable[tuple[str, int, str]],
    query: tuple[str, str, int],
) -> tuple[bool, ...]:
    classes = set(table3_classes_for_query(accepted, query))
    return tuple(label in classes for label in OUTPUT_CLASSES)


def _role_graph(record: Mapping):
    import networkx as nx

    n = _strict_int(record["node_count"], "node_count", minimum=1)
    origins = dict(record["marker_origins"])
    origin_nodes = set(origins.values())
    target_nodes = set(record["candidate_targets"])
    if origin_nodes & target_nodes:
        raise ValueError("origin and candidate-target node sets overlap")
    graph = nx.MultiDiGraph()
    for node in range(n):
        role = "origin" if node in origin_nodes else "candidate" if node in target_nodes else "other"
        graph.add_node(node, role=role)
    for source, label, target in record["primitive_facts"]:
        graph.add_edge(source, target, label=label)
    return nx, graph


def role_graph_prefilter_hash(record: Mapping, iterations: int = 4) -> str:
    """Isomorphism-invariant WL bucket hash; equality only triggers exact VF2."""
    import networkx as nx

    nx_multi, multi = _role_graph(record)
    simple = nx_multi.DiGraph()
    simple.add_nodes_from((node, dict(attrs)) for node, attrs in multi.nodes(data=True))
    labels: dict[tuple[int, int], list[str]] = defaultdict(list)
    for source, target, attrs in multi.edges(data=True):
        labels[(source, target)].append(attrs["label"])
    for (source, target), edge_labels in labels.items():
        simple.add_edge(source, target, labels=",".join(sorted(edge_labels, key=lambda x: LABEL_RANK[x])))
    wl = nx.weisfeiler_lehman_graph_hash(
        simple, node_attr="role", edge_attr="labels", iterations=iterations, digest_size=32,
    )
    return f"{len(simple)}:{simple.number_of_edges()}:{wl}"


def find_role_preserving_isomorphism(record_a: Mapping, record_b: Mapping) -> dict[int, int] | None:
    """Return a directed, edge-labeled role-preserving node map, or None."""
    nx, graph_a = _role_graph(record_a)
    _, graph_b = _role_graph(record_b)
    if graph_a.number_of_nodes() != graph_b.number_of_nodes() or graph_a.number_of_edges() != graph_b.number_of_edges():
        return None
    if role_graph_prefilter_hash(record_a) != role_graph_prefilter_hash(record_b):
        return None

    def node_match(attrs_a, attrs_b):
        return attrs_a.get("role") == attrs_b.get("role")

    def edge_match(attrs_a, attrs_b):
        labels_a = Counter(edge["label"] for edge in attrs_a.values())
        labels_b = Counter(edge["label"] for edge in attrs_b.values())
        return labels_a == labels_b

    matcher = nx.algorithms.isomorphism.MultiDiGraphMatcher(
        graph_a, graph_b, node_match=node_match, edge_match=edge_match,
    )
    return next(matcher.isomorphisms_iter(), None)


def transport_query_through_isomorphism(
    query: tuple[str, str, int],
    record_a: Mapping,
    record_b: Mapping,
    node_map: Mapping[int, int],
) -> tuple[str, str, int]:
    origins_a = dict(record_a["marker_origins"])
    origins_b = {node: marker for marker, node in record_b["marker_origins"]}
    try:
        mapped_markers = sorted((
            origins_b[node_map[origins_a[query[0]]]],
            origins_b[node_map[origins_a[query[1]]]],
        ))
        mapped_target = node_map[query[2]]
    except (KeyError, IndexError) as exc:
        raise ValueError("isomorphism map does not transport this query") from exc
    return mapped_markers[0], mapped_markers[1], mapped_target
