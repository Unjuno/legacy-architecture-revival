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


def propagate(graph, origins):
    """Return accepted path halves by concept, retaining marker/path provenance.

    `graph` maps concept -> iterable of (primitive-link, inverse-flag, target).
    `origins` maps marker IDs to starting concepts. The visited key is the
    paper's focal marker state: (marker, concept, DFA state).
    """
    accepted = defaultdict(list)
    queue = deque((marker, concept, START, (concept,)) for marker, concept in origins.items())
    visited = set()
    while queue:
        marker, concept, state, path = queue.popleft()
        key = (marker, concept, state)
        if key in visited:
            continue
        visited.add(key)
        for shape in ACCEPT.get(state, ()):
            accepted[concept].append((marker, shape, path))
        for label, inverse, target in graph.get(concept, ()):
            nxt = TRANSITIONS.get((state, (label, inverse)))
            if nxt is not None:
                queue.append((marker, target, nxt, path + (target,)))
    return accepted


def propose_collisions(accepted):
    """Propose Table 3 class labels; suggestions are not accepted inferences."""
    out = []
    for concept, entries in accepted.items():
        for i, a in enumerate(entries):
            for b in entries[i + 1:]:
                if a[0] == b[0]:
                    continue
                for cls in COLLISIONS.get(frozenset((a[1], b[1])), ()):
                    out.append({"concept": concept, "marker_a": a[0], "shape_a": a[1], "path_a": a[2], "marker_b": b[0], "shape_b": b[1], "path_b": b[2], "suggestion_class": cls})
    return out
