#!/usr/bin/env python3
"""Registered state-plumbing fixtures for singles-first agenda evaluation."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.agenda import evaluate_agenda, evaluate_agenda_with_state


def main():
    singles = [
        {"id": "s1", "class": "Elaboration", "decision_key": "slot:1", "candidate": "fact:accepted"},
        {"id": "s2", "class": "Elaboration", "decision_key": "slot:2", "candidate": "fact:rejected", "valid": False},
        {"id": "s3", "class": "Elaboration", "decision_key": "slot:3", "candidate": "fact:deferred", "force_deferred": True},
    ]
    competitors = [
        {"id": "c1", "class": "Reference Resolution", "decision_key": "reference:p", "candidate": "person:a"},
        {"id": "c2", "class": "Reference Resolution", "decision_key": "reference:p", "candidate": "person:b"},
    ]
    calls = []

    def resolve_single(item, state):
        calls.append(("single", item["id"], frozenset(state["facts"])))
        if item.get("force_deferred"):
            status = "DEFERRED"
        else:
            status = "ACCEPTED" if item.get("valid", True) else "REJECTED"
        return [{"id": item["id"], "class": item["class"], "candidate": item["candidate"],
                 "status": status, "reason": "fixture resolver"}]

    def resolve_competition(group, state):
        calls.append(("competition", tuple(item["id"] for item in group), frozenset(state["facts"])))
        return [{"id": item["id"], "class": item["class"], "candidate": item["candidate"],
                 "status": "DEFERRED", "reason": "fixture unresolved competition"} for item in group]

    def on_result(row, state):
        if row["status"] == "ACCEPTED":
            state["facts"].add(row["candidate"])

    result, final_state = evaluate_agenda_with_state(
        singles + competitors, resolve_single, resolve_competition, on_result,
        initial_state={"facts": set()},
    )
    assert calls == [
        ("single", "s1", frozenset()),
        ("single", "s2", frozenset({"fact:accepted"})),
        ("single", "s3", frozenset({"fact:accepted"})),
        ("competition", ("c1", "c2"), frozenset({"fact:accepted"})),
    ], calls
    statuses = {row["id"]: row["status"] for row in result}
    assert statuses == {"s1": "ACCEPTED", "s2": "REJECTED", "s3": "DEFERRED",
                       "c1": "DEFERRED", "c2": "DEFERRED"}, statuses
    assert final_state["facts"] == {"fact:accepted"}, final_state

    # The callback trace and returned rows must follow the same ordering.
    assert [entry[1] if entry[0] == "single" else entry[1][0] for entry in calls] == [
        "s1", "s2", "s3", "c1"
    ], calls
    assert [row["id"] for row in result] == ["s1", "s2", "s3", "c1", "c2"], result

    # Comparable inputs mirror built-in partial outcomes through the hooks.
    comparable = [
        {"id": "one", "class": "Elaboration", "decision_key": "one", "candidate": "f1"},
        {"id": "bad", "class": "Elaboration", "decision_key": "bad", "candidate": "f2", "valid": False},
        {"id": "r1", "class": "Reference Resolution", "decision_key": "ref", "candidate": "a", "feature_matches": 2},
        {"id": "r2", "class": "Reference Resolution", "decision_key": "ref", "candidate": "b", "feature_matches": 1},
    ]
    builtin = evaluate_agenda(comparable)

    def mirror_single(item, state):
        status = "REJECTED" if item.get("contradiction", False) or not item.get("valid", True) else "ACCEPTED"
        return [{"id": item["id"], "class": item["class"], "candidate": item.get("candidate"),
                 "status": status, "reason": "mirror"}]

    def mirror_competition(group, state):
        # Reuse built-in semantics only as a parity oracle on this fixture.
        rows = evaluate_agenda(group)
        return rows

    mirrored, _ = evaluate_agenda_with_state(comparable, mirror_single, mirror_competition,
                                             lambda row, state: None)
    assert {row["id"]: row["status"] for row in builtin} == {row["id"]: row["status"] for row in mirrored}

    # A held Double Elaboration remains excluded from state update and appears
    # after ready resolver outcomes in the returned trace.
    held = [{"id": "double", "class": "Double Elaboration", "decision_key": "slot:d", "candidate": "new-instance"}]
    held_calls = []
    held_rows, held_state = evaluate_agenda_with_state(
        held + [singles[0]],
        lambda item, state: (held_calls.append(item["id"]) or [{"id": item["id"], "class": item["class"], "candidate": item["candidate"], "status": "ACCEPTED", "reason": "fixture"}]),
        lambda group, state: [],
        lambda row, state: state["facts"].add(row["candidate"]) if row["status"] == "ACCEPTED" else None,
        initial_state={"facts": set()},
    )
    assert held_calls == ["s1"] and [row["id"] for row in held_rows] == ["s1", "double"]
    assert held_state["facts"] == {"fact:accepted"}
    print("PASS: singleton results update caller state before competition resolution; rejected/deferred items do not enter state")
    print("PASS: adapter result order follows callback order; comparable decisions match pure agenda; held Double Elaboration stays out of state")
    print("LIMIT: resolver and state mutation are fixtures, not reconstructed KODIAK semantics")


if __name__ == "__main__":
    main()
