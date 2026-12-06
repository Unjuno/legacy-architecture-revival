#!/usr/bin/env python3
"""Compile R82 text records and save a data-free mechanics fixture."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from record import compile_record, parse_record

SCHEMA = {
    "weather": {"true": "weather_true", "false": "weather_false"},
    "road": {"true": "road_true", "false": "road_false"},
}
CPTS = (
    "type:cpt; child:weather; parents:none; p:true=0.70",
    "type:cpt; child:road; parents:weather=true; p:true=0.80",
    "type:cpt; child:road; parents:weather=false; p:true=0.10",
)
QES = (
    "type:qe; evidence:weather=true; query:road=true",
    "type:qe; evidence:weather=false; query:road=true",
    "type:qe; evidence:none; query:road=true",
    "type:qe; evidence:none; query:weather=true",
)
EXPECTED = (0.8, 0.1, 0.59, 0.7)
LITERAL_RULES = (
    "0.70::weather_true; 0.30::weather_false.\n"
    "0.80::road_true; 0.20::road_false :- weather_true.\n"
    "0.10::road_true; 0.90::road_false :- weather_false.\n"
)
LITERAL_SUFFIXES = (
    "evidence(weather_true, true).\nquery(road_true).\n",
    "evidence(weather_false, true).\nquery(road_true).\n",
    "query(road_true).\n",
    "query(weather_true).\n",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    compiled_cpts = [compile_record(text, "cpt", SCHEMA) for text in CPTS]
    if "\n".join(compiled_cpts) + "\n" != LITERAL_RULES:
        raise SystemExit("R82_LITERAL_CPT_FIXTURE_MISMATCH")
    # Check strict rejection behavior for malformed examples before archiving.
    invalid = (
        ("type:qe; evidence:none; query:weather=true; extra:x", "qe"),
        ("type:qe; evidence:weather=true,weather=false; query:road=true", "qe"),
        ("type:cpt; child:road; parents:weather=maybe; p:true=0.80", "cpt"),
        ("type:cpt; child:road; parents:none; p:true=0.8", "cpt"),
    )
    for text, kind in invalid:
        try:
            parse_record(text, kind, SCHEMA)
        except ValueError:
            continue
        raise SystemExit("R82_INVALID_RECORD_ACCEPTED")
    queries = []
    for record, expected, suffix in zip(QES, EXPECTED, LITERAL_SUFFIXES):
        compiled = compile_record(record, "qe", SCHEMA)
        queries.append({"record": record, "compiled_qe": compiled,
                        "literal_program": LITERAL_RULES + suffix, "expected": expected})
    fixture = {"schema": SCHEMA, "cpt_records": list(CPTS), "compiled_cpts": compiled_cpts,
               "queries": queries, "invalid_records_rejected": len(invalid),
               "scope": "data-free mechanics only; no model or benchmark"}
    fixture_path = args.output / "fixture.json"
    fixture_path.write_text(json.dumps(fixture, indent=2, sort_keys=True) + "\n")
    script = Path(__file__).resolve()
    parser_path = Path(__file__).with_name("record.py")
    manifest = {"study": "R82 compact typed-record mechanics fixture",
                "status": "FIXTURE_GENERATED_NOT_BENCHMARK_EVIDENCE",
                "fixture_sha256": sha(fixture_path),
                "generator_sha256": sha(script), "record_parser_sha256": sha(parser_path),
                "queries": len(queries), "invalid_records_rejected": len(invalid),
                "confirmation_created": False, "benchmark_claim": False}
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
