"""M0-derived cumulative accepted-record prefixes for R102 attempt 002."""
from __future__ import annotations

from experiments.faustus_minimal.marker_states import ACCEPT, TRANSITIONS
def cumulative_prefix_records(validated, max_steps: int):
    """Return accepted records reachable in <=t edge traversals for each t.

    This is an offline training-label helper. Its output must never enter the
    serving request or be generated for development/confirmation examples.
    The full target continues to come from common.m0_accepted.
    """
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps < 1:
        raise ValueError("max_steps must be a positive integer")
    _, edges, origins = validated
    adjacency = {}
    for u, label, inverse, v in edges:
        adjacency.setdefault(u, []).append((label, inverse, v))

    result = {}
    for marker, origin in origins.items():
        reachable = {(origin, 0)}
        for step in range(1, max_steps + 1):
            expanded = set(reachable)
            for node, state in reachable:
                for label, inverse, target in adjacency.get(node, ()):
                    next_state = TRANSITIONS.get((state, (label, inverse)))
                    if next_state is not None:
                        expanded.add((target, next_state))
            reachable = expanded
            for node, state in reachable:
                for prop in ACCEPT.get(state, ()):
                    result.setdefault(step, set()).add((marker, node, prop))

    # Each key represents a cumulative prefix: accepting rows found earlier
    # remain true at later steps even if the corresponding path cannot extend.
    cumulative = set()
    normalized = {}
    for step in range(1, max_steps + 1):
        cumulative.update(result.get(step, ()))
        normalized[step] = tuple(sorted(cumulative))
    return normalized

