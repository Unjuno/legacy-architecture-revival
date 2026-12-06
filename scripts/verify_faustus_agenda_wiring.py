#!/usr/bin/env python3
"""Registered component wiring fixtures for marker collisions and agenda."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.marker_states import propose_collisions
from experiments.faustus_minimal.agenda import evaluate_agenda


def main():
    # A shared-origin pair is not a collision; distinct origins generate the
    # Table 3 class and retain path provenance through the suggestion row.
    accepted = {"join": [("m1", "Ref", ("o1", "join")),
                         ("m1", "Ref", ("o2", "join")),
                         ("m2", "Ref", ("o3", "join"))]}
    proposals = propose_collisions(accepted)
    assert len(proposals) == 2, proposals
    assert all(p["suggestion_class"] == "Reference Resolution" for p in proposals)
    assert all(p["marker_a"] != p["marker_b"] for p in proposals)
    assert all(p["path_a"] and p["path_b"] for p in proposals)

    # The agenda receives one singleton plus two alternatives under a
    # caller-supplied common decision key. Vary proposal input ordering.
    single = {"id": "single", "class": "Elaboration", "decision_key": "slot:other", "candidate": "x"}
    left = {"id": "left", "class": "Reference Resolution", "decision_key": "pronoun:p", "candidate": "a"}
    right = {"id": "right", "class": "Reference Resolution", "decision_key": "pronoun:p", "candidate": "b"}
    for rows in ([left, right, single], [single, right, left]):
        out = evaluate_agenda(rows)
        assert out[0]["id"] == "single", out
        decisions = {r["id"]: r["status"] for r in out}
        assert decisions == {"single": "ACCEPTED", "left": "DEFERRED", "right": "DEFERRED"}, out

    # The paper motivates storing referential candidates under each reference
    # (Norvig 1989 §9.2, p. 607) and describes elaboration as filling a slot
    # (§9.1, pp. 604-605). The typed key encoding itself is local; IDs are
    # caller-supplied because the KODIAK world model is not implemented.
    by_reference = [
        {"id": "pa", "class": "Reference Resolution", "decision_key": ("reference", "pronoun:p"), "candidate": "a"},
        {"id": "pb", "class": "Reference Resolution", "decision_key": ("reference", "pronoun:p"), "candidate": "b"},
        {"id": "qa", "class": "Reference Resolution", "decision_key": ("reference", "pronoun:q"), "candidate": "a"},
    ]
    out = evaluate_agenda(by_reference)
    decisions = {r["id"]: r["status"] for r in out}
    assert decisions == {"pa": "DEFERRED", "pb": "DEFERRED", "qa": "ACCEPTED"}, out

    by_slot = [
        {"id": "sa", "class": "Elaboration", "decision_key": ("relation-slot", "event:e", "precondition"), "candidate": "filler:a"},
        {"id": "sb", "class": "Elaboration", "decision_key": ("relation-slot", "event:e", "precondition"), "candidate": "filler:b"},
        {"id": "sc", "class": "Elaboration", "decision_key": ("relation-slot", "event:e", "result"), "candidate": "filler:a"},
    ]
    out = evaluate_agenda(by_slot)
    decisions = {r["id"]: r["status"] for r in out}
    assert decisions == {"sa": "DEFERRED", "sb": "DEFERRED", "sc": "ACCEPTED"}, out

    # View Application's source-motivated violation-repair precondition applies
    # to singleton candidates as well as competing groups.
    lone_view = {"id": "view-alone", "class": "View Application",
                 "decision_key": "view:v1", "candidate": "view:a",
                 "rectifies_violation": False}
    out = evaluate_agenda([lone_view])
    assert len(out) == 1 and out[0]["status"] == "REJECTED", out
    assert "not marked as rectifying" in out[0]["reason"], out
    repaired_view = {**lone_view, "id": "view-repaired", "rectifies_violation": True}
    out = evaluate_agenda([repaired_view])
    assert len(out) == 1 and out[0]["status"] == "ACCEPTED", out

    competing_views = [
        {"id": "view-bad", "class": "View Application", "decision_key": "view:v2",
         "candidate": "view:b", "specificity": 10, "rectifies_violation": False},
        {"id": "view-good", "class": "View Application", "decision_key": "view:v2",
         "candidate": "view:c", "specificity": 1, "rectifies_violation": True},
    ]
    out = evaluate_agenda(competing_views)
    decisions = {row["id"]: row["status"] for row in out}
    assert decisions == {"view-bad": "REJECTED", "view-good": "ACCEPTED"}, out
    print("PASS: origin filtering, Table 3 provenance, shared-key competition, singleton/competing View repair checks, and singles-first agenda wiring")
    print("LIMIT: hand-authored paths and decision keys; no KODIAK semantics or key construction")


if __name__ == "__main__":
    main()
