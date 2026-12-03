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
    print("PASS: origin filtering, Table 3 provenance, shared-key competition, and singles-first agenda wiring")
    print("LIMIT: hand-authored paths and decision keys; no KODIAK semantics or key construction")


if __name__ == "__main__":
    main()
