#!/usr/bin/env python3
"""Registered state-plumbing fixtures for singles-first agenda evaluation."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.agenda import evaluate_agenda_with_state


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
    print("PASS: singleton results update caller state before competition resolution; rejected/deferred items do not enter state")
    print("LIMIT: resolver and state mutation are fixtures, not reconstructed KODIAK semantics")


if __name__ == "__main__":
    main()
