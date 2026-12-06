"""Explicit possibility filtering between collision proposals and agenda.

This separates caller-proven impossibility from the later agenda check.
It is an interface for supplied predicates, not a KODIAK type/constraint
system reconstruction.
"""

IMPOSSIBLE = "IMPOSSIBLE"
POSSIBLE = "POSSIBLE"
UNKNOWN = "UNKNOWN"
_OUTCOMES = {IMPOSSIBLE, POSSIBLE, UNKNOWN}


def filter_proposals(proposals, possibility):
    """Partition proposal rows using a callback returning one explicit label.

    Rows marked IMPOSSIBLE are excluded from agenda input. POSSIBLE and
    UNKNOWN rows continue unchanged; neither status means accepted inference.
    Returns buckets with annotated shallow copies, preserving the input rows.
    """
    buckets = {IMPOSSIBLE: [], POSSIBLE: [], UNKNOWN: []}
    for proposal in proposals:
        outcome = possibility(dict(proposal))
        if outcome not in _OUTCOMES:
            raise ValueError(f"possibility callback must return one of {sorted(_OUTCOMES)}")
        buckets[outcome].append(dict(proposal, possibility=outcome))
    return {"impossible": buckets[IMPOSSIBLE], "possible": buckets[POSSIBLE],
            "unknown": buckets[UNKNOWN],
            "agenda_candidates": buckets[POSSIBLE] + buckets[UNKNOWN]}
