#!/usr/bin/env python3
"""Create the small hand-checkable R81 IR/compiler mechanics fixture."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

SCHEMA = {
    "weather": {"true": "weather_true", "false": "weather_false"},
    "road": {"true": "road_true", "false": "road_false"},
}

IR = [
    {"type": "cpt", "child": "weather", "parents": [], "p_true": 0.7},
    {"type": "cpt", "child": "road", "parents": [["weather", "true"]], "p_true": 0.8},
    {"type": "cpt", "child": "road", "parents": [["weather", "false"]], "p_true": 0.1},
]

EXPECTED_PROGRAM = """0.7::weather_true; 0.3::weather_false.
0.8::road_true; 0.2::road_false :- weather_true.
0.1::road_true; 0.9::road_false :- weather_false.
evidence(weather_true, true).
query(road_true).
"""

QUERIES = [
    {"evidence": [["weather", "true"]], "query": ["road", "true"], "expected": 0.8},
    {"evidence": [["weather", "false"]], "query": ["road", "true"], "expected": 0.1},
    {"evidence": [], "query": ["road", "true"], "expected": 0.59},
    {"evidence": [], "query": ["weather", "true"], "expected": 0.7},
]

def compile_cpt(row: dict, schema: dict[str, dict[str, str]]) -> str:
    if row.get("type") != "cpt":
        raise ValueError("unknown IR type")
    child = row["child"]
    p = row["p_true"]
    if child not in schema or isinstance(p, bool) or not isinstance(p, (int, float)) or not 0 <= p <= 1:
        raise ValueError("invalid child or probability")
    body = []
    for parent, value in row["parents"]:
        if parent not in schema or value not in schema[parent]:
            raise ValueError("unknown parent/value")
        body.append(schema[parent][value])
    heads = f"{p:.12g}::{schema[child]['true']}; {1-p:.12g}::{schema[child]['false']}"
    return heads + (" :- " + ", ".join(body) if body else "") + "."

def compile_query(row: dict, schema: dict[str, dict[str, str]]) -> str:
    clauses = []
    for name, value in row["evidence"]:
        clauses.append(f"evidence({schema[name][value]}, true).")
    name, value = row["query"]
    clauses.append(f"query({schema[name][value]}).")
    return "\n".join(clauses)

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    premise = "\n".join(compile_cpt(x, SCHEMA) for x in IR)
    query = compile_query(QUERIES[0], SCHEMA)
    compiled = premise + "\n" + query + "\n"
    if compiled != EXPECTED_PROGRAM:
        raise SystemExit("COMPILER_FIXTURE_MISMATCH")
    records = {"schema": SCHEMA, "ir": IR, "queries": QUERIES, "program": compiled}
    (args.output / "fixture.json").write_text(json.dumps(records, indent=2, sort_keys=True) + "\n")
    manifest = {
        "study": "R81 typed-IR mechanics fixture",
        "status": "FIXTURE_GENERATED_NOT_BENCHMARK_EVIDENCE",
        "records": 4,
        "premise_rules": len(IR),
        "generator_sha256": sha(Path(__file__).resolve()),
        "fixture_sha256": sha(args.output / "fixture.json"),
        "confirmation_created": False,
        "benchmark_claim": False,
    }
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
