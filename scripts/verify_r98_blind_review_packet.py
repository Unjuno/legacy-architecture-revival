#!/usr/bin/env python3
"""Verify R98 blind packet coverage, opaque IDs, blank fields, and gold exclusion."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "experiments/faustus_r87_view_application/r98_semantic_contract_v2.json"
CLAUSE_PACKET = ROOT / "research/R98_V2_BLIND_REVIEW_WORKBOOK.csv"
SIDECAR_PACKET = ROOT / "research/R98_V2_BLIND_SIDECAR_REVIEW.csv"
CASE_PACKET = ROOT / "research/R98_V2_BLIND_CASE_DECISIONS.csv"
MANIFEST = ROOT / "research/R98_V2_BLIND_REVIEW_PACKET_MANIFEST.json"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def blind_id(case_id: str) -> str:
    return "CASE-" + hashlib.sha256(case_id.encode()).hexdigest()[:8].upper()


def main() -> None:
    contract = json.loads(CONTRACT.read_text())
    manifest = json.loads(MANIFEST.read_text())
    clauses, sidecars, cases = map(read_csv, (CLAUSE_PACKET, SIDECAR_PACKET, CASE_PACKET))
    expected_clauses = [(blind_id(case["id"]), clause["text"])
                        for case in contract["cases"] for clause in case["clauses"]]
    observed_clauses = [(row["case_id"], row["text"]) for row in clauses]
    assert observed_clauses == expected_clauses, "clause coverage/order mismatch"
    assert len(sidecars) == sum(len(case["disjointness"]) for case in contract["cases"])
    expected_sidecars = {
        (blind_id(case["id"]), left, right)
        for case in contract["cases"] for left, right in case["disjointness"]
    }
    observed_sidecars = {(r["case_id"], r["disjoint_type_a"], r["disjoint_type_b"]) for r in sidecars}
    assert observed_sidecars == expected_sidecars, "sidecar coverage mismatch"
    assert {r["case_id"] for r in cases} == {blind_id(case["id"]) for case in contract["cases"]}

    clause_response_fields = [key for key in clauses[0] if key.startswith("edge") or key in {
        "clarity", "all_references_resolved", "rationale"}]
    assert all(not row[field] for row in clauses for field in clause_response_fields), "response fields not blank"
    assert all(not row[key] for row in sidecars for key in (
        "sidecar_logically_consistent", "unexplained_or_missing_type_facts", "rationale"))
    assert all(not row[key] for row in cases for key in cases[0] if key != "case_id")
    assert manifest["contract_sha256"] == hashlib.sha256(CONTRACT.read_bytes()).hexdigest()
    assert "declared edge arrays" in manifest["excluded_gold_fields"]
    assert "mechanics expectations" in manifest["excluded_gold_fields"]
    assert "A-v1/A-v2 outputs" in manifest["excluded_gold_fields"]
    assert all(row["case_id"].startswith("CASE-") for row in clauses + sidecars + cases)

    print(json.dumps({
        "status": "BLIND_PACKET_VERIFICATION_PASS",
        "clause_rows": len(clauses), "sidecar_rows": len(sidecars), "case_rows": len(cases),
        "reviewer_response_fields_blank": True,
        "declared_edges_and_expected_decisions_excluded": True,
        "case_ids_opaque": True,
        "contract_sha256": manifest["contract_sha256"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
