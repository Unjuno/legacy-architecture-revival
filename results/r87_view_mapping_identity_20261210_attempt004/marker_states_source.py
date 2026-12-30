"""Partial Norvig (1989) nine-state marker recognizer and collision proposer.

Implements the combined DFA transcribed from Figure 8 (printed p. 601),
Table 2 path-half accept labels, and Table 3 candidate pairings. It does not
implement KODIAK semantics or class-specific agenda acceptance.
"""
from collections import defaultdict, deque

# Table 2 regexes, retained as a readable reference for fixtures/documentation.
PATTERNS = {
    "Elaboration": (("I", False), ("D*", False), ("S", False), ("C", False), ("D*", False)),
    "Ref": (("I", False), ("D*", False)),
    "Filler": (("F", True), ("S", True), ("I", False), ("D*", False)),
    "View": (("I", False), ("D*", False), ("V", False), ("D*", False), ("C", True)),
    "Constraint": (("I", False), ("D*", False), ("S", False)),
}

# Edge labels are (primitive link, inverse traversal).
# State numbers follow the nine nodes in Figure 8, top-to-bottom/left-to-right.
START = 0
TRANSITIONS = {
    (0, ("I", False)): 1,
    (0, ("F", True)): 6,
    (1, ("D", False)): 1,
    (1, ("S", False)): 2,
    (1, ("V", False)): 4,
    (2, ("C", False)): 3,
    (3, ("D", False)): 3,
    (4, ("D", False)): 4,
    (4, ("C", True)): 5,
    (6, ("S", True)): 7,
    (7, ("I", False)): 8,
    (8, ("D", False)): 8,
}
ACCEPT = {
    1: ("Ref",),
    2: ("Constraint",),
    3: ("Elaboration",),
    5: ("View",),
    8: ("Filler",),
}

COLLISIONS = {
    frozenset(("Elaboration", "Elaboration")): ("Double Elaboration",),
    frozenset(("Elaboration", "Ref")): ("Elaboration",),
    frozenset(("Ref", "Ref")): ("Reference Resolution",),
    frozenset(("Constraint", "View")): ("View Application",),
    frozenset(("Elaboration", "Filler")): ("Concretion", "Relation Concretion"),
}


def _pair_shapes(pair):
    ordered = sorted(pair)
    return ordered[0], ordered[-1]


def propagate_with_stats(graph, origins):
    """Run combined recognizer and return accepted halves plus work counts."""
    stats = {"state_expansions": 0, "edge_transition_attempts": 0}
    accepted = defaultdict(list)
    queue = deque((marker, concept, START, (concept,)) for marker, concept in origins.items())
    visited = set()
    while queue:
        marker, concept, state, path = queue.popleft()
        key = (marker, concept, state)
        if key in visited:
            continue
        visited.add(key)
        stats["state_expansions"] += 1
        for shape in ACCEPT.get(state, ()):
            accepted[concept].append((marker, shape, path))
        outgoing = graph.get(concept, ())
        stats["edge_transition_attempts"] += len(outgoing)
        for label, inverse, target in outgoing:
            nxt = TRANSITIONS.get((state, (label, inverse)))
            if nxt is not None:
                queue.append((marker, target, nxt, path + (target,)))
    return accepted, stats


def propagate(graph, origins):
    """Return accepted path halves by concept, retaining marker/path provenance.

    `graph` maps concept -> iterable of (primitive-link, inverse-flag, target).
    `origins` maps marker IDs to starting concepts. The visited key is the
    paper's focal marker state: (marker, concept, DFA state).
    """
    return propagate_with_stats(graph, origins)[0]


def propose_collisions(accepted):
    """Propose Table 3 labels, comparing only property-compatible markers.

    This avoids enumerating every pair of accepted markers at a concept. It
    implements the collision filter in section 8.2, but not KODIAK semantics.
    """
    out = []
    for concept, entries in accepted.items():
        by_shape = defaultdict(list)
        for entry in entries:
            by_shape[entry[1]].append(entry)
        for pair, classes in COLLISIONS.items():
            left, right = _pair_shapes(pair)
            if left == right:
                candidates = ((a, b) for i, a in enumerate(by_shape[left]) for b in by_shape[left][i + 1:])
            else:
                candidates = ((a, b) for a in by_shape[left] for b in by_shape[right])
            for a, b in candidates:
                if a[0] == b[0]:
                    continue
                for cls in classes:
                    out.append({"concept": concept, "marker_a": a[0], "shape_a": a[1], "path_a": a[2], "marker_b": b[0], "shape_b": b[1], "path_b": b[2], "suggestion_class": cls})
    return out


def collision_pair_counts(accepted):
    """Return naive all-pairs and Table-3-compatible pair checks by concept."""
    counts = {}
    for concept, entries in accepted.items():
        by_shape = defaultdict(list)
        for entry in entries:
            by_shape[entry[1]].append(entry)
        compatible = 0
        for pair in COLLISIONS:
            left, right = _pair_shapes(pair)
            if left == right:
                candidates = ((a, b) for i, a in enumerate(by_shape[left]) for b in by_shape[left][i + 1:])
            else:
                candidates = ((a, b) for a in by_shape[left] for b in by_shape[right])
            compatible += sum(a[0] != b[0] for a, b in candidates)
        counts[concept] = {"naive_all_pairs": len(entries) * (len(entries) - 1) // 2,
                           "table3_compatible_pairs": compatible}
    return counts
