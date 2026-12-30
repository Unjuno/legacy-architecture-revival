#!/usr/bin/env python3
"""Finite, data-free counterexamples for the HRR paper's described task semantics."""
from __future__ import annotations

import json
from collections import defaultdict


def chain_support(adj):
    out = defaultdict(int)
    for h, relations in adj.items():
        for r1, mids in relations.items():
            for mid in mids:
                for r2, tails in adj.get(mid, {}).items():
                    out[(r1, r2)] += len(tails)
    return out


def relation_pairs(adj):
    out = defaultdict(set)
    for h, relations in adj.items():
        for r1, mids in relations.items():
            for mid in mids:
                for r2, tails in adj.get(mid, {}).items():
                    for tail in tails:
                        out[(r1, r2)].add((h, tail))
    return out


def main() -> None:
    # One training path makes the relation pair pass a minimum support of one.
    train = {"a": {"r1": {"b"}}, "b": {"r2": {"c"}}}
    # Candidate test paths are built exclusively from test-side edges.
    test = {
        "x": {"r1": {"y"}},
        "y": {"r2": {"z1", "z2"}},
    }
    support = chain_support(train)
    pairs = relation_pairs(test)
    assert support[("r1", "r2")] == 1
    assert pairs[("r1", "r2")] == {("x", "z1"), ("x", "z2")}
    assert not any(
        tail in tails
        for head, relations in train.items()
        for tails in relations.values()
        for tail in tails
        if head == "x"
    )

    # The published single-target row scorer gets 1/2 for a valid set answer;
    # set-valued scoring correctly gets 2/2 for the same output.
    output = "z1"
    rows = ["z1", "z2"]
    singleton_accuracy = sum(output == target for target in rows) / len(rows)
    answer_set_accuracy = float(output in set(rows))
    assert singleton_accuracy == 0.5
    assert answer_set_accuracy == 1.0

    vocab_size = 4
    assert 1 / vocab_size == 0.25
    assert len(rows) / vocab_size == 0.5
    print(json.dumps({
        "status": "PASS_FINITE_PROTOCOL_COUNTEREXAMPLES",
        "train_relation_pair_support": support[("r1", "r2")],
        "test_only_target_pairs": sorted(pairs[("r1", "r2")]),
        "single_target_row_accuracy": singleton_accuracy,
        "set_valued_accuracy": answer_set_accuracy,
        "single_target_uniform_chance": 1 / vocab_size,
        "two_answer_set_uniform_chance": len(rows) / vocab_size,
        "scope": "hand-authored finite logic only; no benchmark data or model",
    }, sort_keys=True))


if __name__ == "__main__":
    main()
