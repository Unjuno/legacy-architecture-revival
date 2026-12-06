#!/usr/bin/env python3
"""Create the small hand-checkable R81 IR/compiler mechanics fixture."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

from common import compile_cpt_ir, compile_qe_ir

SCHEMA = {
    "weather": {"true": "weather_true", "false": "weather_false"},
    "road": {"true": "road_true", "false": "road_false"},
}

IR = [
    {"type": "cpt", "child": "weather", "parents": [], "p_true": 0.7},
    {"type": "cpt", "child": "road", "parents": [["weather", "true"]], "p_true": 0.8},
    {"type": "cpt", "child": "road", "parents": [["weather", "false"]], "p_true": 0.1},
]

EXPECTED_PROGRAM = """0.70::weather_true; 0.30::weather_false.
0.80::road_true; 0.20::road_false :- weather_true.
0.10::road_true; 0.90::road_false :- weather_false.
evidence(weather_true, true).
query(road_true).
"""

QUERIES = [
    {"evidence": [["weather", "true"]], "query": ["road", "true"], "expected": 0.8},
    {"evidence": [["weather", "false"]], "query": ["road", "true"], "expected": 0.1},
    {"evidence": [], "query": ["road", "true"], "expected": 0.59},
    {"evidence": [], "query": ["weather", "true"], "expected": 0.7},
]

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    premise = "\n".join(compile_cpt_ir(x, SCHEMA) for x in IR)
    query = compile_qe_ir({"type": "qe", "evidence": QUERIES[0]["evidence"], "query": QUERIES[0]["query"]}, SCHEMA)
    compiled = premise + "\n" + query + "\n"
    if compiled != EXPECTED_PROGRAM:
        raise SystemExit("COMPILER_FIXTURE_MISMATCH")
    records = {"schema": SCHEMA, "ir": IR, "queries": QUERIES, "program": compiled}
    (args.output / "fixture.json").write_text(json.dumps(records, indent=2, sort_keys=True) + "\n")
    manifest = {
        "study": "R81 typed-IR mechanics fixture",
        "compiler_sha256": sha(Path(__file__).with_name("common.py")),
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
