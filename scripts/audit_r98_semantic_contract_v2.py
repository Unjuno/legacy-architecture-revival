#!/usr/bin/env python3
"""Structural consistency audit for the R98 v2 author-draft fixtures.

This checks only schema, declared node kinds, edge endpoint kinds, and
disjointness references. It does not validate English entailment or labels.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "experiments/faustus_r87_view_application/r98_semantic_contract_v2.json"
ALLOWED = {
    "I": (("individual", "event_instance"), "type"),
    "D": ("type", "type"),
    "S": ("type", "role_slot"),
    "C": ("role_slot", "type"),
    "F": ("role_slot", "individual"),
    "V": ("type", "type"),
}
sys.path.insert(0, str(ROOT))
from scripts.verify_r87_view_application_mechanics import check_case  # noqa: E402


def main() -> None:
    data = json.loads(FIXTURE.read_text())
    assert data["schema"] == "lar-r98-view-application-semantic-contract-v2"
    assert data["status"] == "AUTHOR_DRAFT_PENDING_INDEPENDENT_SEMANTIC_REVIEW"
    case_ids = [case["id"] for case in data["cases"]]
    assert len(case_ids) == len(set(case_ids))
    edge_total = clause_total = disjoint_total = 0
    mechanics_results = []
    for case in data["cases"]:
        entities = case["entities"]
        assert entities and all(kind in {"role_slot", "individual", "event_instance", "type"}
                                for kind in entities.values()), case["id"]
        for clause in case["clauses"]:
            assert clause["text"].strip()
            clause_total += 1
            for edge in clause["edges"]:
                assert len(edge) == 3, (case["id"], edge)
                source, relation, target = edge
                assert relation in ALLOWED, (case["id"], relation)
                assert source in entities and target in entities, (case["id"], edge)
                source_kind, target_kind = ALLOWED[relation]
                source_ok = entities[source] in source_kind if isinstance(source_kind, tuple) else entities[source] == source_kind
                assert source_ok and entities[target] == target_kind, (case["id"], edge)
                edge_total += 1
        for pair in case["disjointness"]:
            assert len(pair) == 2 and pair[0] != pair[1]
            assert all(node in entities and entities[node] == "type" for node in pair), (case["id"], pair)
            disjoint_total += 1

        if "mechanics" in case:
            facts = [tuple(edge) for clause in case["clauses"] for edge in clause["edges"]]
            mechanics = case["mechanics"]
            audit = check_case(case["id"], {
                "facts": facts,
                "event": mechanics["event"],
                "filler": mechanics["filler"],
                "disjoint": [tuple(pair) for pair in case["disjointness"]],
            })
            assert audit["decision"] == mechanics["expected_decision"], (case["id"], audit)
            mechanics_results.append({
                "case_id": case["id"],
                "oracle_runtime_result": audit,
                "expected_result_matched": True,
            })

    print(json.dumps({
        "status": "STRUCTURAL_CONSISTENCY_PASS",
        "fixture_cases": len(case_ids),
        "clauses": clause_total,
        "typed_edges": edge_total,
        "disjointness_pairs": disjoint_total,
        "mechanics_cases_independent_oracle_match": sum("mechanics" in case for case in data["cases"]),
        "mechanics_case_results": mechanics_results,
        "fixture_sha256": hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
        "scope": "schema/node-kind checks plus graph-only replay against the separate R87 path/decision oracle; no English-semantic review, model, corpus, or H1/H2/H3 result",
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
