#!/usr/bin/env python3
"""Build a gold-blind, no-overwrite review packet from R98 semantic contract v2."""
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

CLAUSE_FIELDS = [
    "case_id", "clause_id", "text",
    "edge1_source", "edge1_relation", "edge1_target",
    "edge2_source", "edge2_relation", "edge2_target",
    "edge3_source", "edge3_relation", "edge3_target",
    "clarity", "all_references_resolved", "rationale",
]
SIDECAR_FIELDS = [
    "case_id", "disjoint_type_a", "disjoint_type_b", "D_subtype_assertions",
    "sidecar_logically_consistent", "unexplained_or_missing_type_facts", "rationale",
]
CASE_FIELDS = [
    "case_id", "graph_well_formed", "violation_status", "repairing_view_ids",
    "final_outcome", "selected_view_ids", "ambiguity_or_missing_evidence", "rationale",
]


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite review packet or responses: {path}")
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    if any(p.exists() for p in (CLAUSE_PACKET, SIDECAR_PACKET, CASE_PACKET, MANIFEST)):
        raise FileExistsError("one or more packet outputs already exist; preserve them and create a versioned packet")
    contract = json.loads(CONTRACT.read_text())
    if contract.get("status") != "AUTHOR_DRAFT_PENDING_INDEPENDENT_SEMANTIC_REVIEW":
        raise ValueError("unexpected contract status")

    clause_rows = []
    sidecar_rows = []
    case_rows = []
    for case in contract["cases"]:
        blind_case_id = "CASE-" + hashlib.sha256(case["id"].encode()).hexdigest()[:8].upper()
        case_rows.append({field: "" for field in CASE_FIELDS} | {"case_id": blind_case_id})
        for index, clause in enumerate(case["clauses"], start=1):
            row = {field: "" for field in CLAUSE_FIELDS}
            row.update(case_id=blind_case_id, clause_id=f"{blind_case_id}-C{index:02d}", text=clause["text"])
            clause_rows.append(row)
        d_edges = [edge for clause in case["clauses"] for edge in clause["edges"] if edge[1] == "D"]
        d_summary = "; ".join(f"{src} is a subtype of {dst}" for src, _, dst in d_edges) or "(none stated)"
        for left, right in case["disjointness"]:
            sidecar_rows.append({
                "case_id": blind_case_id, "disjoint_type_a": left, "disjoint_type_b": right,
                "D_subtype_assertions": d_summary,
                "sidecar_logically_consistent": "", "unexplained_or_missing_type_facts": "", "rationale": "",
            })

    write_csv(CLAUSE_PACKET, CLAUSE_FIELDS, clause_rows)
    write_csv(SIDECAR_PACKET, SIDECAR_FIELDS, sidecar_rows)
    write_csv(CASE_PACKET, CASE_FIELDS, case_rows)
    packet_manifest = {
        "schema": "lar-r98-blind-review-packet-v1",
        "status": "BLANK_PACKET_PENDING_INDEPENDENT_REVIEW",
        "contract_sha256": hashlib.sha256(CONTRACT.read_bytes()).hexdigest(),
        "clause_rows": len(clause_rows),
        "sidecar_rows": len(sidecar_rows),
        "included_fields": {
            "clause_packet": ["case_id", "clause_id", "text", "blank reviewer edge/clarity/rationale fields"],
            "sidecar_packet": ["case_id", "declared disjoint type pair", "D assertions", "blank reviewer assessment/rationale fields"],
            "case_packet": ["opaque case_id", "blank graph/violation/repair/outcome assessment fields"],
        },
        "excluded_gold_fields": ["declared edge arrays", "intended checks", "mechanics expectations", "A-v1/A-v2 outputs"],
        "no_overwrite": True,
    }
    MANIFEST.write_text(json.dumps(packet_manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "BLIND_PACKET_BUILT", "clause_rows": len(clause_rows),
                      "sidecar_rows": len(sidecar_rows), "case_rows": len(case_rows),
                      "gold_fields_in_packet": False}, indent=2))


if __name__ == "__main__":
    main()
