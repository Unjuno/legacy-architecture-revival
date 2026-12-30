#!/usr/bin/env python3
"""Verify R98 two-phase packet coverage and absence of gold-derived D hints."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "experiments/faustus_r87_view_application/r98_semantic_contract_v2.json"
CLAUSE_PACKET = ROOT / "research/R98_V2_BLIND_REVIEW_WORKBOOK_R2.csv"
SIDECAR_PACKET = ROOT / "research/R98_V2_BLIND_SIDECAR_REVIEW_R2.csv"
CASE_PACKET = ROOT / "research/R98_V2_BLIND_CASE_DECISIONS_R2.csv"
MANIFEST = ROOT / "research/R98_V2_BLIND_REVIEW_PACKET_MANIFEST_R2.json"


def read(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def blind_id(case_id: str) -> str:
    return "CASE-" + hashlib.sha256(case_id.encode()).hexdigest()[:8].upper()


def main() -> None:
    contract = json.loads(CONTRACT.read_text())
    manifest = json.loads(MANIFEST.read_text())
    clause_rows, sidecar_rows, case_rows = map(read, (CLAUSE_PACKET, SIDECAR_PACKET, CASE_PACKET))
    expected_text = [(blind_id(case["id"]), clause["text"])
                     for case in contract["cases"] for clause in case["clauses"]]
    assert [(row["case_id"], row["text"]) for row in clause_rows] == expected_text
    expected_sidecars = {(blind_id(case["id"]), left, right)
                         for case in contract["cases"] for left, right in case["disjointness"]}
    observed_sidecars = {(row["case_id"], row["disjoint_type_a"], row["disjoint_type_b"])
                         for row in sidecar_rows}
    assert observed_sidecars == expected_sidecars
    assert {row["case_id"] for row in case_rows} == {blind_id(case["id"]) for case in contract["cases"]}
    # All response fields begin blank; critically, sidecar D facts are reviewer-derived, not gold-seeded.
    assert all(not any(value for key, value in row.items() if key not in {"case_id", "clause_id", "text"})
               for row in clause_rows)
    assert all(not row["reviewer_derived_D_assertions"] and not row["sidecar_logically_consistent"]
               and not row["unexplained_or_missing_type_facts"] and not row["rationale"]
               for row in sidecar_rows)
    assert all(not any(value for key, value in row.items() if key != "case_id") for row in case_rows)
    assert manifest["contract_sha256"] == hashlib.sha256(CONTRACT.read_bytes()).hexdigest()
    assert manifest["sidecar_D_assertions_seeded_from_gold"] is False
    assert "declared edge arrays" in manifest["excluded_gold_fields"]
    assert all(row["case_id"].startswith("CASE-") for row in clause_rows + sidecar_rows + case_rows)

    print(json.dumps({
        "status": "BLIND_PACKET_R2_VERIFICATION_PASS",
        "clause_rows": len(clause_rows), "sidecar_rows": len(sidecar_rows), "case_rows": len(case_rows),
        "opaque_case_ids": True, "all_response_fields_blank": True,
        "gold_D_edges_excluded_from_sidecar": True, "clause_coverage_exact": True,
        "contract_sha256": manifest["contract_sha256"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
