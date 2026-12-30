"""Validated serving inputs and exact M0 route for R102."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from experiments.faustus_minimal.marker_states import ACCEPT, TRANSITIONS
from experiments.faustus_r21b.factored import descriptors

EDGE_TYPES = (
    ("I", False), ("D", False), ("S", False), ("C", False),
    ("F", True), ("S", True), ("V", False), ("C", True),
)
PROPERTIES = ("Elaboration", "Ref", "Filler", "View", "Constraint")
EDGE_TYPE_INDEX = {kind: i for i, kind in enumerate(EDGE_TYPES)}


def validate_request(raw: Any) -> tuple[int, list[tuple[int, str, bool, int]], dict[str, int]]:
    """Validate serving-only JSON and canonicalize duplicate edge facts."""
    if not isinstance(raw, dict) or set(raw) != {"nodes", "edges", "origins"}:
        raise ValueError("serving request must contain exactly nodes, edges, origins")
    n = raw["nodes"]
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("nodes must be a positive integer")
    edge_input = raw["edges"]
    if not isinstance(edge_input, list):
        raise ValueError("edges must be a list")
    edges: set[tuple[int, str, bool, int]] = set()
    allowed = set(EDGE_TYPES)
    for row in edge_input:
        if not isinstance(row, (list, tuple)) or len(row) != 4:
            raise ValueError("each edge must be (u, link, inverse, v)")
        u, link, inverse, v = row
        if isinstance(u, bool) or not isinstance(u, int) or isinstance(v, bool) or not isinstance(v, int):
            raise ValueError("edge endpoints must be integers")
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("edge endpoint outside declared node range")
        if not isinstance(link, str) or not isinstance(inverse, bool) or (link, inverse) not in allowed:
            raise ValueError("unknown link type or inverse flag")
        edges.add((u, link, inverse, v))
    origins_in = raw["origins"]
    if not isinstance(origins_in, dict) or not origins_in:
        raise ValueError("origins must be a nonempty marker-to-node object")
    origins: dict[str, int] = {}
    for marker, node in origins_in.items():
        if not isinstance(marker, str) or not marker:
            raise ValueError("marker names must be nonempty strings")
        if isinstance(node, bool) or not isinstance(node, int) or not 0 <= node < n:
            raise ValueError("marker origin outside declared node range")
        origins[marker] = node
    if len(set(origins)) != len(origins):
        raise ValueError("duplicate marker names")
    return n, sorted(edges), dict(sorted(origins.items()))


def strict_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON object key: {key}")
        out[key] = value
    return out


def load_request(path: str | Path) -> tuple[dict[str, Any], tuple[int, list[tuple[int, str, bool, int]], dict[str, int]]]:
    raw = json.loads(Path(path).read_text(), object_pairs_hook=strict_object)
    validated = validate_request(raw)
    return raw, validated


def graph_from_validated(validated):
    n, edges, origins = validated
    graph: dict[int, list[tuple[str, bool, int]]] = {u: [] for u in range(n)}
    for u, link, inverse, v in edges:
        graph[u].append((link, inverse, v))
    return graph, origins


def m0_accepted(validated) -> set[tuple[str, int, str]]:
    """Run the path-free nine-state DFA M0 on canonical validated relations."""
    from collections import deque

    graph, origins = graph_from_validated(validated)
    accepted: set[tuple[str, int, str]] = set()
    for marker, origin in origins.items():
        queue = deque([(origin, 0)])
        visited = {(origin, 0)}
        while queue:
            node, state = queue.popleft()
            for prop in ACCEPT.get(state, ()):
                accepted.add((marker, node, prop))
            for link, inverse, target in graph[node]:
                next_state = TRANSITIONS.get((state, (link, inverse)))
                if next_state is not None:
                    key = (target, next_state)
                    if key not in visited:
                        visited.add(key)
                        queue.append(key)
    return accepted


def canonical_descriptors(accepted: set[tuple[str, int, str]]):
    # factored.descriptors expects (marker, concept, shape), matching this schema.
    return descriptors(accepted)


def output_object(accepted: set[tuple[str, int, str]]) -> dict[str, list]:
    desc = canonical_descriptors(accepted)
    return {
        "accepted": [list(row) for row in sorted(accepted)],
        "descriptors": [list(row) for row in sorted(desc)],
    }

