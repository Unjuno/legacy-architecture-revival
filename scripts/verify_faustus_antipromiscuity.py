#!/usr/bin/env python3
"""Registered §8.3 source-explicit eligibility fixtures (Norvig 1989)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.antipromiscuity import (
    ELIGIBLE, SUPPRESSED, UNSPECIFIED, candidate_eligibility, gate_suggestions,
    select_top_m_promiscuous,
)
from experiments.faustus_minimal.marker_states import propagate_with_stats, propose_collisions


def main():
    # Dynamic top-m selection given precomputed sample counts. Alphabetical
    # tie-breaking is an explicit local convention, with no source attribution.
    counts = {"c": 7, "a": 5, "b": 5, "d": 1}
    assert select_top_m_promiscuous(counts, 0) == frozenset()
    assert select_top_m_promiscuous(counts, 2) == frozenset(("a", "c"))
    assert select_top_m_promiscuous(counts, 3) == frozenset(("a", "b", "c"))
    assert select_top_m_promiscuous(counts, 9) == frozenset(counts)
    for bad_counts, bad_m in ((counts, -1), (counts, 1.5), ({"x": -1}, 1), ({"x": 1.2}, 1)):
        try:
            select_top_m_promiscuous(bad_counts, bad_m)
        except ValueError:
            pass
        else:
            raise AssertionError((bad_counts, bad_m))

    # Pure policy fixtures: reference roles and promiscuity are caller inputs.
    assert candidate_eligibility("Elaboration", promiscuous=True) == SUPPRESSED
    assert candidate_eligibility("Double Elaboration", promiscuous=True) == SUPPRESSED
    assert candidate_eligibility("Reference Resolution", promiscuous=True,
                                 origin_reference_flags=(False, False)) == SUPPRESSED
    assert candidate_eligibility("Reference Resolution", promiscuous=True,
                                 origin_reference_flags=(True, False)) == ELIGIBLE
    assert candidate_eligibility("Reference Resolution", promiscuous=True,
                                 origin_reference_flags=(True, True)) == SUPPRESSED
    assert candidate_eligibility("View Application", promiscuous=True) == UNSPECIFIED
    assert candidate_eligibility("Concretion", promiscuous=True) == UNSPECIFIED
    assert candidate_eligibility("Reference Resolution", promiscuous=True) == UNSPECIFIED
    assert candidate_eligibility("View Application", promiscuous=False) == ELIGIBLE

    # Two Ref paths meet at a caller-designated promiscuous concept. Gate is
    # downstream: accepted path records are identical, and proposal rows are
    # unchanged apart from the explicit eligibility annotation.
    graph = {"A": [("I", False, "join")], "B": [("I", False, "join")]}
    origins = {"a": "A", "b": "B"}
    accepted, _ = propagate_with_stats(graph, origins)
    accepted_again, _ = propagate_with_stats(graph, origins)
    assert accepted == accepted_again
    proposals = propose_collisions(accepted)
    assert len(proposals) == 1 and proposals[0]["suggestion_class"] == "Reference Resolution"

    none_reference = gate_suggestions(proposals, promiscuous_concepts={"join"},
                                      origin_is_reference={"a": False, "b": False})
    assert len(none_reference["suppressed"]) == 1
    exactly_one = gate_suggestions(proposals, promiscuous_concepts={"join"},
                                   origin_is_reference={"a": True, "b": False})
    assert len(exactly_one["eligible"]) == 1
    assert {k: len(v) for k, v in exactly_one.items()} == {"eligible": 1, "suppressed": 0, "unspecified": 0}
    missing_role = gate_suggestions(proposals, promiscuous_concepts={"join"},
                                   origin_is_reference={"a": True})
    assert len(missing_role["unspecified"]) == 1
    control = gate_suggestions(proposals, promiscuous_concepts=set(), origin_is_reference={})
    assert len(control["eligible"]) == 1
    assert control["eligible"][0] == dict(proposals[0], eligibility=ELIGIBLE)
    print("PASS: §8.3 source-explicit eligibility fixtures; accepted path records unchanged")
    print("LIMIT: caller-provided labels/roles; unenumerated promiscuous classes remain UNSPECIFIED")


if __name__ == "__main__":
    main()
