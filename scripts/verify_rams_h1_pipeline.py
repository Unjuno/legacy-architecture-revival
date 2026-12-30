"""Project-authored checks for the frozen RAMS width-16 input pipeline."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.rams_h1.pipeline import (
    candidate_pairs,
    classical_context,
    classical_features,
    enumerate_spans,
    gold_graph,
)
from experiments.rams_h1.schema import Event, RoleEdge, Span


def main():
    sentences = [["A", "soldier", "attacked"], ["a", "vehicle"]]
    event = Event(Span(2, 2), "Conflict.Attack")
    spans = tuple(enumerate_spans(sentences, width_cap=2))
    assert len(spans) == 8
    assert Span(0, 1) in spans
    assert Span(2, 3) not in spans  # sentence boundary cannot be crossed
    pairs = tuple(candidate_pairs(sentences, event, {"Attacker", "Target"}, width_cap=2))
    assert len(pairs) == 16
    context = classical_context(sentences, event)
    features = classical_features(context, pairs[0])
    assert "event_role=Conflict.Attack|Attacker" in features
    assert "candidate_first=a" in features
    assert "trigger_token=attacked" in features

    row = {
        "evt_triggers": [[2, 2, [["Conflict.Attack", 1.0]]]],
        "gold_evt_links": [
            [[2, 2], [0, 1], "evt000arg01Attacker"],
            [[2, 2], [3, 4], "evt000arg02Target"],
        ],
    }
    graph = gold_graph(row, width_cap=2)
    assert graph.exact_triples() == (
        (2, 2, "Conflict.Attack", "Attacker", 0, 1),
        (2, 2, "Conflict.Attack", "Target", 3, 4),
    )
    print("PASS: width-16 candidate, boundary, feature and gold-edge pipeline fixture")


if __name__ == "__main__":
    main()
