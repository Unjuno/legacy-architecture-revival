#!/usr/bin/env python3
"""Exact Python-integer bitset transitive closure for R84."""
from __future__ import annotations


def closure_masks(n_nodes: int, edges: list[list[int]]) -> list[int]:
    """Return reachable-node bit masks, including each node itself."""
    masks = [1 << i for i in range(n_nodes)]
    for source, target in edges:
        masks[source] |= 1 << target
    changed = True
    while changed:
        changed = False
        for source in range(n_nodes):
            expanded = masks[source]
            pending = masks[source]
            while pending:
                bit = pending & -pending
                pending ^= bit
                node = bit.bit_length() - 1
                expanded |= masks[node]
            if expanded != masks[source]:
                masks[source] = expanded
                changed = True
    return masks


def answer_query(closure: list[int], facts: list[int], target: int) -> int:
    target_bit = 1 << target
    return int(any(closure[fact] & target_bit for fact in facts))
