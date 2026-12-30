"""Data-free hand-authored contract checks for the RAMS graph prototype."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.rams_h1.schema import Event, EventRoleGraph, RoleEdge, Span


def main():
    event_a = Event(Span(3, 3), "Conflict.Attack")
    event_b = Event(Span(8, 8), "Conflict.Attack")
    graph = EventRoleGraph.from_edges([
        RoleEdge(event_a, "Attacker", Span(0, 1)),
        RoleEdge(event_a, "Target", Span(5, 5)),
        RoleEdge(event_a, "Attacker", Span(0, 1)),  # duplicate fact
        RoleEdge(event_b, "Target", Span(9, 10)),
    ])
    assert graph.query(event_a, "Attacker") == (Span(0, 1),)
    assert graph.query(event_a, "Target") == (Span(5, 5),)
    assert graph.query(event_b, "Target") == (Span(9, 10),)
    assert graph.query(event_b, "Attacker") == ()
    assert len(graph.edges) == 3
    assert graph.exact_triples() == (
        (3, 3, "Conflict.Attack", "Attacker", 0, 1),
        (3, 3, "Conflict.Attack", "Target", 5, 5),
        (8, 8, "Conflict.Attack", "Target", 9, 10),
    )

    for make_invalid in (lambda: Span(-1, 0), lambda: Span(2, 1)):
        try:
            Event(make_invalid(), "Conflict.Attack")
        except ValueError:
            pass
        else:
            raise AssertionError("invalid inclusive span was accepted")
    print("PASS: 8 RAMS graph schema/executor contract assertions")


if __name__ == "__main__":
    main()
