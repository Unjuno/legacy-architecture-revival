#!/usr/bin/env python3
"""Independent literal-program oracle for R82's mechanics fixture.

This verifier intentionally does not import the R82 parser/compiler.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

from problog import get_evaluatable
from problog.program import PrologString

RULES = (
    "0.70::weather_true; 0.30::weather_false.\n"
    "0.80::road_true; 0.20::road_false :- weather_true.\n"
    "0.10::road_true; 0.90::road_false :- weather_false.\n"
)
CASES = (
    ("evidence(weather_true, true).\nquery(road_true).\n", 0.8),
    ("evidence(weather_false, true).\nquery(road_true).\n", 0.1),
    ("query(road_true).\n", 0.59),
    ("query(weather_true).\n", 0.7),
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    fixture = json.loads(args.fixture.read_text())
    if len(fixture.get("queries", [])) != len(CASES):
        raise SystemExit("R82_FIXTURE_QUERY_COUNT_MISMATCH")
    rows = []
    for i, ((suffix, expected), item) in enumerate(zip(CASES, fixture["queries"])):
        program = RULES + suffix
        if item["literal_program"] != program:
            raise SystemExit(f"R82_LITERAL_ORACLE_SOURCE_MISMATCH_CASE_{i}")
        values = get_evaluatable().create_from(PrologString(program)).evaluate()
        if len(values) != 1:
            raise SystemExit(f"R82_QUERY_CARDINALITY_MISMATCH_CASE_{i}")
        actual = float(next(iter(values.values())))
        if abs(actual - expected) > 1e-12 or abs(float(item["expected"]) - expected) > 1e-12:
            raise SystemExit(f"R82_POSTERIOR_MISMATCH_CASE_{i}")
        rows.append({"case": i, "expected": expected, "actual": actual,
                     "absolute_error": abs(actual - expected), "status": "PASS"})
    result = {"study": "R82 typed-record mechanics independent literal oracle",
              "status": "INDEPENDENT_PROBLOG_ORACLE_MATCH",
              "problog_version": version("problog"), "cases": rows,
              "fixture_sha256": hashlib.sha256(args.fixture.read_bytes()).hexdigest(),
              "benchmark_claim": False, "confirmation_created": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
