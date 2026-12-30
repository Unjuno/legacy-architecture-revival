#!/usr/bin/env python3
"""Registered end-of-text agenda queue-control fixtures."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.agenda import drain_end_of_text


def main():
    calls = []
    initial = [{"id": "first", "class": "Double Elaboration", "candidate": "fact:one"}]

    def cascade(batch, state):
        calls.append((tuple(row["id"] for row in batch), frozenset(state["facts"])))
        row = batch[0]
        if row["id"] == "first":
            return ([{"id": "first", "status": "ACCEPTED", "candidate": "fact:one"}],
                    [{"id": "followup", "class": "Reference Resolution", "candidate": "fact:two"}])
        return ([{"id": "followup", "status": "ACCEPTED", "candidate": "fact:two"}], [])

    def record(row, state):
        state["facts"].add(row["candidate"])

    out = drain_end_of_text(initial, cascade, record, initial_state={"facts": set()})
    assert out["status"] == "DRAINED" and out["rounds"] == 2 and out["remaining"] == []
    assert calls == [(('first',), frozenset()), (('followup',), frozenset({"fact:one"}))]
    assert out["state"]["facts"] == {"fact:one", "fact:two"}

    # Empty initial queue drains without invoking the resolver.
    empty = drain_end_of_text([], lambda batch, state: (_ for _ in ()).throw(AssertionError()),
                              lambda row, state: None)
    assert empty["status"] == "DRAINED" and empty["rounds"] == 0

    # Repeated unresolved work is preserved and stops explicitly.
    unresolved = [{"id": "wait", "class": "Reference Resolution"}]
    stalled = drain_end_of_text(
        unresolved,
        lambda batch, state: ([{"id": "wait", "status": "DEFERRED"}], unresolved),
        lambda row, state: None,
    )
    assert stalled["status"] == "NO_PROGRESS" and stalled["remaining"] == unresolved

    # DEFERRED result rows must be requeued even when the callback forgets to
    # return the candidate in new_suggestions.
    deferred_only = drain_end_of_text(
        unresolved,
        lambda batch, state: ([{"id": "wait", "status": "DEFERRED"}], []),
        lambda row, state: None,
    )
    assert deferred_only["status"] == "NO_PROGRESS" and deferred_only["remaining"] == unresolved

    # An updated suggestion with the same stable ID replaces the stale
    # deferred row and counts as progress.
    refreshed_seen = []
    def refresh_same_id(batch, state):
        row = batch[0]
        refreshed_seen.append(row["revision"])
        if row["revision"] == 0:
            return ([{"id": "wait", "status": "DEFERRED"}],
                    [{"id": "wait", "revision": 1}])
        return ([{"id": "wait", "status": "ACCEPTED", "candidate": "fact:refreshed"}], [])
    refreshed = drain_end_of_text(
        [{"id": "wait", "revision": 0}], refresh_same_id,
        lambda row, state: state["facts"].add(row["candidate"]) if row["status"] == "ACCEPTED" else None,
        initial_state={"facts": set()},
    )
    assert refreshed["status"] == "DRAINED" and refreshed_seen == [0, 1]
    assert refreshed["state"]["facts"] == {"fact:refreshed"}

    # Endless novelty is bounded and remaining work is not dropped.
    def endless(batch, state):
        index = int(batch[0]["id"])
        return ([{"id": batch[0]["id"], "status": "REJECTED"}], [{"id": str(index + 1)}])
    bounded = drain_end_of_text([{"id": "0"}], endless, lambda row, state: None, max_rounds=3)
    assert bounded["status"] == "MAX_ROUNDS" and bounded["rounds"] == 3
    assert bounded["remaining"] == [{"id": "3"}]

    # Nonaccepted results cannot update accepted state.
    no_fact = drain_end_of_text(
        [{"id": "reject"}],
        lambda batch, state: ([{"id": "reject", "status": "REJECTED", "candidate": "bad"}], []),
        record, initial_state={"facts": set()},
    )
    assert no_fact["state"]["facts"] == set()
    print("PASS: terminal agenda drains finite cascades, exposes accepted state, and retains stalled/bounded work")
    print("LIMIT: callbacks and stop guards are generic mechanics, not FAUSTUS end-of-text semantics")


if __name__ == "__main__":
    main()
