"""Independent, result-only adjudication for the shared WordNet smoke."""
from __future__ import annotations

import json
import sys
from pathlib import Path


EXPECT = {
    "W1": ("PASS", "up", "LEFT_ENTAILS_RIGHT", "@", "YES", 1, 1),
    "W2": ("PASS", "down", "LEFT_ENTAILS_RIGHT", "A", "NO", 1, 0),
    "W3": ("PASS", "up", "RIGHT_ENTAILS_LEFT", "A", "NO", 1, 0),
    "S1": ("UNSUPPORTED_SCOPE", "nonmonotone", None, None, None, 0, 0),
    "S2": ("UNSUPPORTED_SCOPE", "unsupported", None, None, None, 0, 0),
}


def verify(path):
    payload = json.loads(path.read_text())
    rows = {r["case_id"]: r for r in payload["cases"]}
    errors = []
    if set(rows) != set(EXPECT):
        errors.append("case_inventory_mismatch")
    for case_id, expected in EXPECT.items():
        if case_id not in rows:
            continue
        row = rows[case_id]
        out = row["result"]
        observed = (out.get("status"), out.get("polarity"), out.get("lexical_evidence"),
                    out.get("relation"), out.get("answer"), row.get("primary_calls"),
                    row.get("fallback_calls"))
        if observed != expected:
            errors.append(f"{case_id}:contract_mismatch:{observed}!={expected}")
        if expected[0] != "PASS" and ("answer" in out or out.get("relation") is not None):
            errors.append(f"{case_id}:unsupported_case_has_answer_or_relation")
    result = {"status": "PASS_WORDNET_SHARED_EXECUTOR_MECHANICS_ONLY" if not errors else "FAIL",
              "case_count": len(rows), "errors": errors, "benchmark_data_accessed": False}
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_wordnet_shared_executor_smoke.py RUN.json")
    result = verify(Path(sys.argv[1]))
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(0 if result["status"].startswith("PASS") else 1)
