"""Independently verify the saved attempt002 route outputs without spaCy."""

import json
from pathlib import Path


EXPECTED = {
    "U1": {"polarity": "up", "edit_relation": "@", "composed_relation": "@", "answer": "YES"},
    "D1": {"polarity": "down", "edit_relation": "A", "composed_relation": "A", "answer": "NO"},
}
REQUIRED_STAGES = {
    "tokenize_parse_and_label_normalization_seconds",
    "premise_scope_seconds",
    "token_alignment_seconds",
    "synthetic_lexical_relation_and_polarity_map_seconds",
    "five_relation_composition_seconds",
    "answer_decoding_seconds",
    "full_case_seconds",
}


def verify(path=None):
    if path is None:
        path = (Path(__file__).resolve().parents[2]
                / "results/natlog_fullpath_synthetic_20261210_attempt002/audit.json")
    payload = json.loads(Path(path).read_text())
    assert payload["status"] == "PASS_ROUTE_WIRING_ONLY"
    assert payload["case_count"] == payload["passed_cases"] == 2
    rows = {row["case_id"]: row for row in payload["cases"]}
    assert set(rows) == set(EXPECTED)
    checked = 0
    for case_id, expected in EXPECTED.items():
        row = rows[case_id]
        assert row["status"] == "PASS"
        observed = row["observed"]
        for key, value in expected.items():
            assert observed[key] == value, (case_id, key, observed.get(key), value)
        assert len([edit for edit in observed["alignment"] if edit["op"] == "SUB"]) == 1
        assert all(edit["op"] in {"KEEP", "SUB"} for edit in observed["alignment"])
        assert REQUIRED_STAGES <= row["stages"].keys()
        assert all(row["stages"][stage] >= 0 for stage in REQUIRED_STAGES)
        checked += 1
    return {"status": "PASS_INDEPENDENT_SAVED_OUTPUT_AUDIT", "cases_checked": checked,
            "verified_fields": ["polarity", "edit_relation", "composed_relation", "answer",
                                "single_substitution_alignment", "stage_timing_presence"]}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
