"""Bounded relation-table compilation and one-step marker-passing runtime."""
from __future__ import annotations


def compile_table(logits):
    """Map each ordered pair of four base relations to the best head label."""
    if len(logits) != 4 or any(len(row) != 4 for row in logits):
        raise ValueError("expected 4x4 body-relation pairs")
    rules = []
    for left in range(4):
        for right in range(4):
            scores = list(logits[left][right])
            if len(scores) != 4:
                raise ValueError("expected four consequent scores per probe")
            # max() returns the lowest consequent ID on exact ties.
            head = 4 + max(range(4), key=lambda i: scores[i])
            rules.append((left, right, head))
    return rules


def one_step_closure(edges, rules):
    """Apply each non-recursive (body1, body2) -> head rule once."""
    by_source_relation = {}
    for source, relation, target in edges:
        by_source_relation.setdefault((source, relation), []).append(target)
    table = {(left, right): head for left, right, head in rules}
    derived = set()
    for source, relation1, middle in edges:
        for relation2 in range(4):
            head = table[(relation1, relation2)]
            for target in by_source_relation.get((middle, relation2), ()):
                derived.add((source, head, target))
    return derived


def answer_queries(edges, rules, queries):
    """Return booleans for (source, derived_relation, target) query triples."""
    derived = one_step_closure(edges, rules)
    return [tuple(query) in derived for query in queries]
