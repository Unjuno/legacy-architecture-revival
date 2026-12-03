#!/usr/bin/env python3
"""Registered segment-boundary Double Elaboration queue fixtures."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.agenda import partition_segment_suggestions


def main():
    pending = [
        {"id": "old", "class": "Double Elaboration", "created_segment": 1},
        {"id": "current", "class": "Double Elaboration", "created_segment": 2},
        {"id": "ref", "class": "Reference Resolution"},
    ]
    original = [dict(row) for row in pending]
    ordinary = partition_segment_suggestions(pending, 2)
    assert [row["id"] for row in ordinary["ready"]] == ["old", "ref"]
    assert [row["id"] for row in ordinary["held"]] == ["current"]

    terminal = partition_segment_suggestions(pending, 2, end_of_text=True)
    assert [row["id"] for row in terminal["ready"]] == ["old", "current", "ref"]
    assert terminal["held"] == []
    assert pending == original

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
