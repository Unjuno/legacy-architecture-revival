#!/usr/bin/env python3
"""Registered per-segment orchestration fixtures using synthetic graphs."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.segment_runner import run_marker_segment
from experiments.faustus_minimal.fact_store import apply_agenda_result


def graph_builder(facts, segment):
    # Synthetic graph compilation: a learned/accepted relation adds one I edge.
    assert isinstance(facts, frozenset)
    if segment == "later" and "fact:prior-link" in facts:
        return {"later-origin": [("I", False, "later-target")]}
    return {}


def main():
    empty = frozenset()
    initial = run_marker_segment("later", {"m": "later-origin"}, graph_builder, empty)
    assert initial["accepted_paths"] == {}

    accepted_facts, status = apply_agenda_result(
        empty, {"id": "a", "status": "ACCEPTED", "candidate": "prior relation"},
        fact_id="fact:prior-link",
    )
    assert status == "ADDED"
    later = run_marker_segment("later", {"m": "later-origin"}, graph_builder, accepted_facts)
    assert later["accepted_paths"]["later-target"] == [("m", "Ref", ("later-origin", "later-target"))]
    assert later["proposals"] == []

    rejected_facts, status = apply_agenda_result(
        empty, {"id": "r", "status": "REJECTED", "candidate": "prior relation"},
        fact_id="fact:prior-link",
    )
    assert status == "REJECTED" and rejected_facts == empty
    later_rejected = run_marker_segment("later", {"m": "later-origin"}, graph_builder, rejected_facts)
    assert later_rejected["accepted_paths"] == {}

    # Graph builder cannot mutate its accepted-fact snapshot or alter the store.
    def bad_builder(facts, segment):
        try:
            facts.add("mutation")
        except AttributeError:
            pass
        else:
            raise AssertionError("graph builder snapshot must be immutable")
        return {}
    run_marker_segment("check", {"m": "origin"}, bad_builder, accepted_facts)
    assert accepted_facts == {"fact:prior-link"}
    print("PASS: accepted facts reach later segment graph construction; rejected facts do not")
    print("LIMIT: synthetic graph builder and fact-to-edge mapping; no KODIAK cross-sentence semantics")


if __name__ == "__main__":
    main()
