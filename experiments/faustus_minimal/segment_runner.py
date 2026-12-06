"""Per-text-piece marker-pass orchestration with caller-built graph views."""
from .marker_states import propagate_with_stats, propose_collisions


def run_marker_segment(segment, origins, graph_builder, accepted_fact_ids):
    """Build a segment graph from accepted facts and run marker propagation.

    `graph_builder(fact_snapshot, segment)` is caller-supplied and receives an
    immutable snapshot. This function does not apply agenda results or mutate
    the accepted-fact store. It returns only this segment's accepted path
    halves, Table 3 proposals, and work counters.
    """
    fact_snapshot = frozenset(accepted_fact_ids)
    graph = graph_builder(fact_snapshot, segment)
    accepted, stats = propagate_with_stats(graph, origins)
    paths = {concept: list(entries) for concept, entries in accepted.items()}
    return {"accepted_paths": paths, "proposals": propose_collisions(accepted), "stats": stats}
