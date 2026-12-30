#!/usr/bin/env python3
"""Audit R98's authored compositional challenge without benchmark generation."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "experiments/faustus_r87_view_application/r98_grammar_challenge.json"
sys.path.insert(0, str(ROOT))
from experiments.faustus_r87_view_application.baseline_a import predict, predict_r98


def main() -> None:
    data = json.loads(FIXTURE.read_text())
    assert data["status"] == "DATA_FREE_AUTHORED_FIXTURES_ONLY"
    cases = data["cases"]
    ids = [case["id"] for case in cases]
    assert len(ids) == len(set(ids))
    exact = 0
    edge_counts: dict[str, int] = {}
    unknown = []
    r98_exact = 0
    r98_rows = []
    for case in cases:
        text = case["text"]
        edges = case["edges"]
        assert edges and all(len(edge) == 3 for edge in edges)
        # Each case is a single-edge fixture or an authored compositional
        # sentence bundle. The audit intentionally checks only whether A-v1
        # can recover every relation/direction from a single text as one edge;
        # multi-edge construction adequacy is separately human-reviewable.
        pred_rel, pred_source_first = predict(text)
        if len(edges) == 1:
            src, relation, dst = edges[0]
            source_first = text.index(src) < text.index(dst)
            ok = pred_rel == relation and pred_source_first == source_first
            exact += ok
            edge_counts[relation] = edge_counts.get(relation, 0) + 1
            r98_rel, r98_direction = predict_r98(text)
            r98_ok = r98_rel == relation and r98_direction == source_first
            r98_exact += r98_ok
            r98_rows.append({"id": case["id"], "predicted": [r98_rel, r98_direction],
                             "gold": [relation, source_first], "exact": r98_ok})
            if not ok:
                unknown.append({"id": case["id"], "pred": [pred_rel, pred_source_first],
                                "gold": [relation, source_first]})
    # The finite fixtures are a parser-ceiling smoke only. X cases contain
    # repeated local propositions and are never expanded into scored rows.
    compositions = [case for case in cases if case["id"].startswith("X")]
    result = {
        "status": "DATA_FREE_AUDIT_ONLY",
        "fixture_count": len(cases),
        "single_edge_fixture_count": len(cases) - len(compositions),
        "single_edge_exact_correct": exact,
        "single_edge_exact_accuracy": exact / (len(cases) - len(compositions)),
        "per_relation_fixture_counts": edge_counts,
        "composition_fixture_count": len(compositions),
        "composition_edge_counts": {case["id"]: len(case["edges"]) for case in compositions},
        "a_v1_errors": unknown,
        "a_v2_diagnostic_correct": r98_exact,
        "a_v2_diagnostic_accuracy": r98_exact / (len(cases) - len(compositions)),
        "a_v2_diagnostic_rows": r98_rows,
        "scope": "hand-authored grammar audit only; no sampled rows, data split, model, or H1/H2/H3 result"
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
