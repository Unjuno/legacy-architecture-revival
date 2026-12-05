#!/usr/bin/env python3
"""Registered segment-boundary Double Elaboration queue fixtures."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.agenda import (
    partition_segment_suggestions, evaluate_segment_agenda,
)


def main():
    pending = [
        {"id": "old", "class": "Double Elaboration", "created_segment": 1, "decision_key": "slot:old", "candidate": "old-filler"},
        {"id": "current", "class": "Double Elaboration", "created_segment": 2, "decision_key": "slot:current", "candidate": "current-filler"},
        {"id": "ref", "class": "Reference Resolution", "decision_key": "ref:p", "candidate": "person"},
    ]
    original = [dict(row) for row in pending]
    ordinary = partition_segment_suggestions(pending, 2)
    assert [row["id"] for row in ordinary["ready"]] == ["old", "ref"]
    assert [row["id"] for row in ordinary["held"]] == ["current"]

    terminal = partition_segment_suggestions(pending, 2, end_of_text=True)
    assert [row["id"] for row in terminal["ready"]] == ["old", "current", "ref"]
    assert terminal["held"] == []
    assert pending == original

    resolved = []
    def resolve(item, state):
        resolved.append(item["id"])
        status = "DEFERRED" if item["id"] == "old" else "ACCEPTED"
        return [{"id": item["id"], "class": item["class"], "candidate": item.get("candidate"),
                 "status": status, "reason": "fixture resolver"}]
    def compete(group, state):
        return [r for item in group for r in resolve(item, state)]
    result = evaluate_segment_agenda(
        [pending[0]], pending[1:], 2, resolve, compete,
        lambda row, state: None,
    )
    assert resolved == ["old", "ref"], resolved
    assert [row["id"] for row in result["pending"]] == ["current", "old"]

    # Terminal mode releases the held current-segment candidate. If it stays
    # deferred, its complete source row remains for Step 6 drain handling.
    terminal_seen = []
    def terminal_resolver(item, state):
        terminal_seen.append(item["id"])
        return [{"id": item["id"], "class": item["class"], "candidate": "terminal",
                 "status": "DEFERRED", "reason": "terminal callback defers"}]
    terminal_result = evaluate_segment_agenda(
        result["pending"], [], 2, terminal_resolver,
        lambda group, state: [r for item in group for r in terminal_resolver(item, state)],
        lambda row, state: None, end_of_text=True,
    )
    assert set(terminal_seen) == {"current", "old"}
    assert {row["id"] for row in terminal_result["pending"]} == {"current", "old"}

    for rows, segment in (([{"id": "d", "class": "Double Elaboration"}], 1),
                          ([{"id": "d", "class": "Double Elaboration", "created_segment": 2}], 1)):
        try:
            partition_segment_suggestions(rows, segment)
        except ValueError:
            pass
        else:
            raise AssertionError((rows, segment))
    try:
        partition_segment_suggestions([], -1)
    except ValueError:
        pass
    else:
        raise AssertionError("negative segment must fail")
    print("PASS: current Double Elaborations wait; prior-segment and terminal candidates release; metadata errors fail explicitly")
    print("LIMIT: caller segment indices and boundary scheduling; no KODIAK agenda evaluator")


if __name__ == "__main__":
    main()
