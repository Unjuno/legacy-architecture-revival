#!/usr/bin/env python3
"""Audit R90's data-free marker path rules against literal fixtures and join oracle."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from r90_rules import marker_execute, oracle_execute


FIXTURES = [
    {"id": "gp_positive", "facts": [("parent", "a", "b"), ("parent", "b", "c")], "query": ("grandparent", "a", "c"), "expected": True},
    {"id": "parent_direction_does_not_reverse", "facts": [("parent", "b", "a"), ("parent", "c", "b")], "query": ("grandparent", "a", "c"), "expected": False},
    {"id": "aunt_uncle_positive", "facts": [("sibling", "a", "b"), ("parent", "b", "c")], "query": ("aunt_uncle", "a", "c"), "expected": True},
    {"id": "sibling_symmetry", "facts": [("sibling", "b", "a"), ("parent", "a", "c")], "query": ("aunt_uncle", "b", "c"), "expected": True},
    {"id": "step_parent_positive", "facts": [("spouse", "a", "b"), ("parent", "b", "c")], "query": ("step_parent", "a", "c"), "expected": True},
    {"id": "step_parent_excludes_direct_parent", "facts": [("spouse", "a", "b"), ("parent", "b", "c"), ("parent", "a", "c")], "query": ("step_parent", "a", "c"), "expected": False},
    {"id": "missing_second_hop", "facts": [("parent", "a", "b")], "query": ("grandparent", "a", "c"), "expected": False},
    {"id": "wrong_aunt_uncle_path_order", "facts": [("parent", "a", "b"), ("sibling", "b", "c")], "query": ("aunt_uncle", "a", "c"), "expected": False},
    {"id": "multiple_middle_nodes_and_duplicate_fact", "facts": [("parent", "a", "b"), ("parent", "b", "d"), ("parent", "a", "c"), ("parent", "c", "d"), ("parent", "a", "b")], "query": ("grandparent", "a", "d"), "expected": True},
    {"id": "parent_cycle_with_valid_path", "facts": [("parent", "a", "b"), ("parent", "b", "a"), ("parent", "b", "c")], "query": ("grandparent", "a", "c"), "expected": True},
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = []
    for fixture in FIXTURES:
        marker = marker_execute(fixture["facts"], fixture["query"])
        oracle = oracle_execute(fixture["facts"], fixture["query"])
        rows.append({
            "fixture_id": fixture["id"],
            "expected": fixture["expected"],
            "marker_output": marker,
            "oracle_output": oracle,
            "pass": marker == fixture["expected"] and oracle == fixture["expected"],
        })
    output = {
        "protocol": "R90 data-free marker mechanics; no text/model/data generation",
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "fixture_count": len(rows),
        "pass_count": sum(row["pass"] for row in rows),
        "mismatch_count": sum(not row["pass"] for row in rows),
        "marker_oracle_agreement_count": sum(row["marker_output"] == row["oracle_output"] for row in rows),
        "fixtures": rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key != "fixtures"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
