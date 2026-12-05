#!/usr/bin/env python3
"""Registered caller-ID fact-store mechanics fixtures."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.fact_store import apply_agenda_result, double_elaboration_is_redundant


def main():
    facts = frozenset({"fact:existing", "fact:component-a", "fact:component-b"})
    accepted = {"id": "s1", "status": "ACCEPTED", "candidate": "fact:component-a"}
    same, status = apply_agenda_result(facts, accepted, fact_id="fact:component-a")
    assert same == facts and status == "REDUNDANT"

    rejected, status = apply_agenda_result(facts, {"id": "r", "status": "REJECTED", "candidate": "new"}, fact_id="fact:new")
    assert rejected == facts and status == "REJECTED"
    deferred, status = apply_agenda_result(facts, {"id": "d", "status": "DEFERRED", "candidate": "new"}, fact_id="fact:new")
    assert deferred == facts and status == "DEFERRED"

    # The candidate conflicts with an existing toy fact. Predicate semantics
    # and IDs are caller supplied, not asserted to match KODIAK.
    conflicts = {frozenset(("fact:existing", "fact:opposite"))}
    def contradicts(candidate, known):
        assert isinstance(known, frozenset)
        return any(frozenset((candidate, existing)) in conflicts for existing in known)

    unchanged, status = apply_agenda_result(
        facts, {"id": "c", "status": "ACCEPTED", "candidate": "fact:opposite"},
        fact_id="fact:opposite", contradicts=contradicts,
    )
    assert unchanged == facts and status == "CONTRADICTED"

    now_possible, status = apply_agenda_result(
        {"fact:component-a"}, {"id": "c", "status": "ACCEPTED", "candidate": "fact:opposite"},
        fact_id="fact:opposite", contradicts=contradicts,
    )
    assert now_possible == {"fact:component-a", "fact:opposite"} and status == "ADDED"

    # A novel accepted candidate without a conflicting known fact is inserted.
    added, status = apply_agenda_result(
        {"fact:existing"}, {"id": "n", "status": "ACCEPTED", "candidate": "fact:new"},
        fact_id="fact:new", contradicts=contradicts,
    )
    assert added == {"fact:existing", "fact:new"} and status == "ADDED"
    assert len(added) == 2

    components = ("fact:surrounder", "fact:water-border")
    assert not double_elaboration_is_redundant(set(), components)
    assert not double_elaboration_is_redundant({components[0]}, components)
    assert double_elaboration_is_redundant(set(components), components)
    try:
        double_elaboration_is_redundant(set(), ("only-one",))
    except ValueError:
        pass
    else:
        raise AssertionError("Double Elaboration redundancy requires two component IDs")
    print("PASS: caller-ID insertion is idempotent; rejected/deferred/contradicted facts do not mutate the store; Double Elaboration redundancy requires both adopted components")
    print("LIMIT: fact IDs and contradiction predicate are toy caller inputs, not KODIAK semantics")


if __name__ == "__main__":
    main()
