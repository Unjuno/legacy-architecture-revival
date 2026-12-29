"""Ordered pair-local programs. Acquisition is symbolic imitation."""
from collections import defaultdict
from itertools import combinations, product
from .marker_states import PATTERNS, COLLISIONS, propose_collisions


def known():
    return tuple((min(pair), max(pair), classes) for pair, classes in COLLISIONS.items())


def acquire(teacher=propose_collisions, witnesses=2):
    entries = [(i, shape, ()) for i, shape in enumerate(list(PATTERNS) * witnesses)]
    grouped = {}
    for row in teacher({0: entries}):
        pair = row['shape_a'], row['shape_b']
        grouped.setdefault(pair, {})[row['suggestion_class']] = None
    return tuple((a, b, tuple(labels)) for (a, b), labels in grouped.items())


def compile_table(table):
    seen = set()
    for a, b, labels in table:
        if (a not in PATTERNS or b not in PATTERNS or a > b or (a, b) in seen
                or type(labels) is not tuple or not labels or len(set(labels)) != len(labels)
                or any(type(label) is not str or not label for label in labels)):
            raise ValueError('invalid pair rule')
        seen.add((a, b))

    def execute(accepted):
        out = []
        for concept, entries in accepted.items():
            if len(entries) < 2:
                continue
            groups = defaultdict(list)
            for entry in entries:
                groups[entry[1]].append(entry)
            for left, right, labels in table:
                if left not in groups or right not in groups:
                    continue
                pairs = (combinations(groups[left], 2) if left == right
                         else product(groups[left], groups[right]))
                for a, b in pairs:
                    if a[0] != b[0]:
                        for label in labels:
                            out.append(dict_literal(concept, a, b, label))
        return out
    return execute


def dict_literal(concept, a, b, label):
    return {"concept": concept, "marker_a": a[0], "shape_a": a[1], "path_a": a[2],
            "marker_b": b[0], "shape_b": b[1], "path_b": b[2], "suggestion_class": label}
