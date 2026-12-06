#!/usr/bin/env python3
"""Registered three-stage candidate-filter mechanics fixtures."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.candidate_filter import filter_proposals
from experiments.faustus_minimal.agenda import evaluate_agenda


def main():
    proposals = [
        {"id": "mary_male", "concept": "animal", "marker_a": "mary", "marker_b": "pronoun",
         "suggestion_class": "Reference Resolution", "path_a": ("mary", "animal"), "path_b": ("he", "animal")},
        {"id": "boy_male", "concept": "person", "marker_a": "boy", "marker_b": "pronoun",
         "suggestion_class": "Reference Resolution", "path_a": ("boy", "person"), "path_b": ("he", "person")},
        {"id": "unknown_relation", "concept": "abstract", "marker_a": "a", "marker_b": "b",
         "suggestion_class": "Concretion", "path_a": ("a", "abstract"), "path_b": ("b", "abstract")},
    ]
    original = [dict(row) for row in proposals]
    outcomes = {"mary_male": "IMPOSSIBLE", "boy_male": "POSSIBLE", "unknown_relation": "UNKNOWN"}
    seen = []

    def fixture_predicate(row):
        seen.append(row["id"])
        return outcomes[row["id"]]

    filtered = filter_proposals(proposals, fixture_predicate)
    assert seen == ["mary_male", "boy_male", "unknown_relation"]
    assert [r["id"] for r in filtered["impossible"]] == ["mary_male"]
    assert [r["id"] for r in filtered["possible"]] == ["boy_male"]
    assert [r["id"] for r in filtered["unknown"]] == ["unknown_relation"]
    assert [r["id"] for r in filtered["agenda_candidates"]] == ["boy_male", "unknown_relation"]
    assert [{k: v for k, v in r.items() if k != "possibility"} for r in filtered["agenda_candidates"]] == [original[1], original[2]]
    assert proposals == original

    # Possibility is not acceptance: agenda still receives a separate result.
    agenda_inputs = [dict(row, **{"class": row["suggestion_class"]},
                          decision_key=row["id"], candidate=row["marker_a"],
                          valid=row["possibility"] != "UNKNOWN")
                     for row in filtered["agenda_candidates"]]
    agenda_rows = evaluate_agenda(agenda_inputs)
    assert {r["id"]: r["status"] for r in agenda_rows} == {"boy_male": "ACCEPTED", "unknown_relation": "REJECTED"}
    # The agenda's later caller-supplied validity result is independent of the
    # filter outcome; UNKNOWN is not silently upgraded to possible/accepted.
    assert {r["id"]: r["possibility"] for r in filtered["agenda_candidates"]} == {"boy_male": "POSSIBLE", "unknown_relation": "UNKNOWN"}
    try:
        filter_proposals(proposals, lambda row: "MAYBE")
    except ValueError:
        pass
    else:
        raise AssertionError("invalid predicate outcome must fail explicitly")
    print("PASS: only caller-proven impossible candidates are filtered; possible/unknown retain provenance for later agenda checks")
    print("LIMIT: predicate outcomes are hand-authored; no KODIAK hierarchy or semantic matching implemented")


if __name__ == "__main__":
    main()
