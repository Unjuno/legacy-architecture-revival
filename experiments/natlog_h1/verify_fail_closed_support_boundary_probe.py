"""Independent adjudication for the NatLog support-boundary probe output."""
from __future__ import annotations

import json
import sys
from pathlib import Path


EXPECTED = {
    "U1": ("PASS", "up", "@", "YES"),
    "D1": ("PASS", "down", "A", "NO"),
    "I1": ("UNSUPPORTED_ALIGNMENT_SHAPE", None, None, None),
    "X1": ("UNSUPPORTED_ALIGNMENT_SHAPE", None, None, None),
    "M1": ("UNSUPPORTED_POLARITY", None, None, None),
    "N1": ("UNSUPPORTED_POLARITY", None, None, None),
    "D2": ("UNSUPPORTED_POLARITY", None, None, None),
    "L1": ("UNSUPPORTED_LEXICAL_RELATION", None, None, None),
}


def verify(path: Path) -> dict:
    payload = json.loads(path.read_text())
    rows = {row["case_id"]: row for row in payload["cases"]}
    errors = []
    if set(rows) != set(EXPECTED):
        errors.append("case_inventory_mismatch")
    for case_id, expected in EXPECTED.items():
        row = rows.get(case_id)
        if row is None:
            continue
        status, polarity, relation, answer = expected
        if row.get("status") != status:
            errors.append(f"{case_id}:status:{row.get('status')}!={status}")
        observed = row.get("observed", {})
        if status == "PASS":
            got = (row.get("status"), observed.get("polarity"), observed.get("composed_relation"), observed.get("answer"))
            if got != expected:
                errors.append(f"{case_id}:answer_contract_mismatch:{got}")
        else:
            if "answer" in row or "answer" in observed:
                errors.append(f"{case_id}:unsupported_row_has_answer")
            if case_id in {"I1", "X1", "M1"}:
                ops = [item["op"] for item in row.get("alignment", [])]
                nonkeep = [op for op in ops if op != "KEEP"]
                if case_id in {"I1", "X1"} and not (len(nonkeep) == 1 and nonkeep[0] in {"INSERT", "DELETE"}):
                    errors.append(f"{case_id}:expected_single_insert_or_delete:{ops}")
                if case_id == "M1" and len(nonkeep) != 2:
                    errors.append(f"{case_id}:expected_two_nonkeep_edits:{ops}")
            if case_id == "N1":
                tags = [t.get("tag") for t in row.get("premise_tree", []) if t.get("text", "").lower() == "tallest"]
                if row.get("polarity") != "nonmonotone" or tags != ["JJS"]:
                    errors.append(f"N1:superlative_tag_scope_mismatch:{tags}:{row.get('polarity')}")
            if case_id == "D2" and "The" not in {t.get("text") for t in row.get("premise_tree", [])}:
                errors.append("D2:missing_ordinary_determiner")
            if case_id == "L1" and row.get("lexical_relation") != "no_hypernym_relation":
                errors.append(f"L1:expected_no_hypernym:{row.get('lexical_relation')}")
    return {"status": "PASS_FAIL_CLOSED_MECHANICS_ONLY" if not errors else "FAIL", "cases": len(rows),
            "errors": errors, "no_benchmark_oracle_used": True}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_fail_closed_support_boundary_probe.py OUTPUT.json")
    result = verify(Path(sys.argv[1]))
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(0 if result["status"].startswith("PASS") else 1)
