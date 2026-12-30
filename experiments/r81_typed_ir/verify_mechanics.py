#!/usr/bin/env python3
"""Independent literal-oracle replay for the tiny R81 compiler fixture."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from problog import get_evaluatable
from problog.program import PrologString

RULES = """0.70::weather_true; 0.30::weather_false.
0.80::road_true; 0.20::road_false :- weather_true.
0.10::road_true; 0.90::road_false :- weather_false.
"""
CASES = [
    ("evidence(weather_true, true).\nquery(road_true).\n", 0.8),
    ("evidence(weather_false, true).\nquery(road_true).\n", 0.1),
    ("query(road_true).\n", 0.59),
    ("query(weather_true).\n", 0.7),
]

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    data = json.loads(args.fixture.read_text())
    if len(data["queries"]) != len(CASES):
        raise SystemExit("FIXTURE_CASE_COUNT_MISMATCH")
    rows = []
    for i, (suffix, expected) in enumerate(CASES):
        program = RULES + suffix
        if i == 0 and program != data["program"]:
            raise SystemExit("INDEPENDENT_LITERAL_PROGRAM_MISMATCH")
        values = get_evaluatable().create_from(PrologString(program)).evaluate()
        if len(values) != 1:
            raise SystemExit("QUERY_CARDINALITY_MISMATCH")
        actual = float(next(iter(values.values())))
        stored = data["queries"][i]["expected"]
        if abs(actual - expected) > 1e-12 or abs(stored - expected) > 1e-12:
            raise SystemExit(f"POSTERIOR_MISMATCH_CASE_{i}")
        rows.append({"case": i, "expected": expected, "actual": actual, "absolute_error": abs(actual-expected), "status": "PASS"})
    out = {
        "study": "R81 typed-IR mechanics fixture independent replay",
        "status": "INDEPENDENT_PROBLOG_ORACLE_MATCH",
        "problog_version": __import__("importlib.metadata", fromlist=["version"]).version("problog"),
        "cases": rows,
        "fixture_sha256": hashlib.sha256(args.fixture.read_bytes()).hexdigest(),
        "benchmark_claim": False,
        "confirmation_created": False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps(out, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
