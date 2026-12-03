"""Caller-ID accepted-fact storage with separate contradiction predicate.

The helper is intentionally representation agnostic. It does not recover
KODIAK fact identity, unification, retraction, or relation semantics.
"""


def apply_agenda_result(facts, result, *, fact_id, contradicts=None):
    """Return `(new_facts, status)` for one agenda result.

    Only ACCEPTED results are considered for insertion. `fact_id` is a stable
    caller-supplied identity. Reapplication is idempotent and returns
    `REDUNDANT`. If supplied, `contradicts(candidate, known_facts)` may reject
    an insertion with `CONTRADICTED`; it cannot mutate the store because it
    receives a frozenset snapshot. REJECTED and DEFERRED results are unchanged.
    """
    known = frozenset(facts)
    status = result["status"]
    if status != "ACCEPTED":
        return known, status
    if fact_id in known:
        return known, "REDUNDANT"
    if contradicts is not None and contradicts(result.get("candidate"), known):
        return known, "CONTRADICTED"
    return known | {fact_id}, "ADDED"
