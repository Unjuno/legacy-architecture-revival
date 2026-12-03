"""Partial Norvig (1989) path-half recognizers and collision proposer.

This module implements Table 2/3 path shapes only. It does not implement
KODIAK semantics, class-specific inference acceptance, or a complete FAUSTUS.
"""
from collections import defaultdict, deque

# Tokens are (primitive link, inverse traversal); star marks zero-or-more D.
PATTERNS = {
    "Elaboration": [("I", False, False), ("D", False, True), ("S", False, False), ("C", False, False), ("D", False, True)],
    "Ref": [("I", False, False), ("D", False, True)],
    "Filler": [("F", True, False), ("S", True, False), ("I", False, False), ("D", False, True)],
    "View": [("I", False, False), ("D", False, True), ("V", False, False), ("D", False, True), ("C", True, False)],
    "Constraint": [("I", False, False), ("D", False, True), ("S", False, False)],
}

COLLISIONS = {
    frozenset(("Elaboration", "Elaboration")): ("Double Elaboration",),
    frozenset(("Elaboration", "Ref")): ("Elaboration",),
    frozenset(("Ref", "Ref")): ("Reference Resolution",),
    frozenset(("Constraint", "View")): ("View Application",),
    frozenset(("Elaboration", "Filler")): ("Concretion", "Relation Concretion"),
}


def _closure(pattern, states):
    states = set(states)
    changed = True
    while changed:
        changed = False
        for i in tuple(states):
            if i < len(pattern) and pattern[i][2] and i + 1 not in states:
                states.add(i + 1); changed = True
    return states


def _advance(pattern, states, edge):
    label, inverse = edge
    out = set()
    for i in _closure(pattern, states):
        if i == len(pattern):
            continue
        want, inv, star = pattern[i]
        if (label, inverse) != (want, inv):
            continue
        out.add(i if star else i + 1)
    return _closure(pattern, out)


def propagate(graph, origins):
    """Return accepted marker properties by concept, with origin provenance.

    graph maps concept -> iterable of (primitive-link, inverse-flag, target).
    Each origin is a hashable marker identifier mapped to its starting concept.
    A marker's visited key is (marker, concept, pattern-name, NFA-state-set).
    """
    accepted = defaultdict(list)
    queue = deque()
    visited = set()
    for marker, concept in origins.items():
        for name, pattern in PATTERNS.items():
            states = _closure(pattern, {0})
            item = (marker, concept, name, frozenset(states), (concept,))
            queue.append(item)
    while queue:
        marker, concept, name, states, path = queue.popleft()
        key = (marker, concept, name, states)
        if key in visited:
            continue
        visited.add(key)
        pattern = PATTERNS[name]
        if len(pattern) in states:
            accepted[concept].append((marker, name, path))
        for label, inverse, target in graph.get(concept, ()):
            nxt = frozenset(_advance(pattern, states, (label, inverse)))
            if nxt:
                queue.append((marker, target, name, nxt, path + (target,)))
    return accepted


def propose_collisions(accepted):
    """Propose class labels for colliding marker-path halves; no acceptance."""
    out = []
    for concept, entries in accepted.items():
        for i, a in enumerate(entries):
            for b in entries[i + 1:]:
                if a[0] == b[0]:
                    continue
                classes = COLLISIONS.get(frozenset((a[1], b[1])), ())
                for cls in classes:
                    out.append({"concept": concept, "marker_a": a[0], "shape_a": a[1], "path_a": a[2], "marker_b": b[0], "shape_b": b[1], "path_b": b[2], "suggestion_class": cls})
    return out
