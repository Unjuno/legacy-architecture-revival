"""Source-explicit Norvig (1989) §8.3 candidate eligibility rules.

This policy is deliberately separate from marker propagation, Table 3 path
recognition, semantic validation, and agenda acceptance. Caller supplies both
the promiscuity label and the explicit-reference role of each marker origin.
"""

ELIGIBLE = "ELIGIBLE"
SUPPRESSED = "SUPPRESSED"
UNSPECIFIED = "UNSPECIFIED"

ELABORATION_FAMILY = frozenset(("Elaboration", "Double Elaboration"))


def select_top_m_promiscuous(marker_counts, m):
    """Select concepts with the m largest sample marker counts.

    Ties are broken by ascending concept ID (string form) for reproducibility;
    this tie rule is an implementation convention, not attributed to Norvig.
    Counts must be nonnegative integers and m a nonnegative integer. The
    caller is responsible for choosing a representative sample and m.
    """
    if type(m) is not int or m < 0:
        raise ValueError("m must be a nonnegative integer")
    normalized = []
    for concept, count in marker_counts.items():
        if type(count) is not int or count < 0:
            raise ValueError("marker counts must be nonnegative integers")
        normalized.append((concept, count))
    ranked = sorted(normalized, key=lambda item: (-item[1], str(item[0])))
    return frozenset(concept for concept, _ in ranked[:m])


def candidate_eligibility(inference_class, *, promiscuous, origin_reference_flags=()):
    """Return gate status for a proposed inference class.

    `ELIGIBLE` means only that this gate permits normal downstream handling.
    For a promiscuous Ref+Ref proposal, the two origin flags must be supplied;
    absent/ill-formed role data is kept `UNSPECIFIED`, never guessed.
    """
    if not promiscuous:
        return ELIGIBLE
    if inference_class in ELABORATION_FAMILY:
        return SUPPRESSED
    if inference_class == "Reference Resolution":
        flags = tuple(origin_reference_flags)
        if len(flags) != 2 or any(type(flag) is not bool for flag in flags):
            return UNSPECIFIED
        return ELIGIBLE if sum(flags) == 1 else SUPPRESSED
    return UNSPECIFIED


def gate_suggestions(suggestions, *, promiscuous_concepts, origin_is_reference):
    """Partition already-proposed rows without changing propagation records.

    Returns three lists (`eligible`, `suppressed`, `unspecified`). The final
    bucket is retained for explicit caller review; it is never silently dropped.
    `origin_is_reference` maps marker IDs to caller-audited bool values.
    """
    result = {ELIGIBLE: [], SUPPRESSED: [], UNSPECIFIED: []}
    for suggestion in suggestions:
        concept = suggestion["concept"]
        flags = tuple(origin_is_reference.get(marker) for marker in
                      (suggestion["marker_a"], suggestion["marker_b"]))
        status = candidate_eligibility(
            suggestion["suggestion_class"],
            promiscuous=concept in promiscuous_concepts,
            origin_reference_flags=flags,
        )
        result[status].append(dict(suggestion, eligibility=status))
    return {"eligible": result[ELIGIBLE], "suppressed": result[SUPPRESSED],
            "unspecified": result[UNSPECIFIED]}
